"""The harness with fake models. No API calls."""

import asyncio

import pytest
from pydantic_ai import ModelResponse, ToolCallPart
from pydantic_ai.models.function import DeltaToolCall, FunctionModel

from harness import guard
from harness.chat import Chat
from harness.jobs import arithmetic, make_job_agent
from harness.service import Service, ServiceConfig
from harness.trace import Trace


def job_model(messages, info):
    """Searches once, then answers."""
    if len(messages) > 2:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"found": True, "answer": "It costs 1950.35."})])
    return ModelResponse(parts=[ToolCallPart("calculate", {"expression": "1950 + 0.35"}),
                                ToolCallPart("search_parts", {"query": "Velmar coupling"})])


def inventing_job_model(messages, info):
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"found": True, "answer": "It costs 412.50."})])


def scripted(*replies, delay=0.0):
    """A chat model that gives each reply in turn: a string, or (tool name, json arguments)."""
    queue, seen = list(replies), []

    async def stream(messages, info):
        seen.append(messages)
        await asyncio.sleep(delay)
        reply = queue.pop(0)
        if isinstance(reply, str):
            for word in reply.split(" "):
                yield word + " "
        else:
            yield {0: DeltaToolCall(name=reply[0], json_args=reply[1], tool_call_id=f"c{len(seen)}")}

    return FunctionModel(stream_function=stream), seen


def make_chat(model, delay=0.05, **switches):
    trace, shown = Trace(), []
    service = Service(trace, ServiceConfig(default_delay=delay))
    return Chat(service, trace, shown.append, model=model, job_model=FunctionModel(job_model), **switches), shown, trace


START = ("start_job", '{"question": "What does the Velmar coupling cost?"}')


async def wait_idle(chat):
    await asyncio.sleep(0.02)
    while not chat.idle:
        await asyncio.sleep(0.01)


async def test_answer_is_printed_under_its_question():
    model, _ = scripted(START)
    chat, shown, _ = make_chat(model)
    chat.submit("price of the velmar coupling?")
    await asyncio.sleep(0.4)
    assert shown == ["Started job 1: What does the Velmar coupling cost?",
                     "Job 1 finished: What does the Velmar coupling cost?\n  It costs 1950.35."]
    await chat.close()


async def test_messages_and_commands_are_taken_while_the_model_is_busy():
    model, _ = scripted(START, "Still here.", delay=0.3)
    chat, shown, trace = make_chat(model)
    chat.submit("price?")
    chat.submit("hello?")
    chat.submit("/jobs")
    assert [e["message"] for e in trace.events if e["kind"] == "user_accepted"] == [1, 2, 3]
    assert shown == ["0 running, 0 in total"]
    await chat.close()


async def test_cancel_command_stops_the_job_and_its_answer():
    model, _ = scripted(START)
    chat, shown, trace = make_chat(model, delay=0.2)
    chat.submit("price?")
    await wait_idle(chat)
    chat.submit("/cancel 1")
    await asyncio.sleep(0.4)
    assert shown[-1] == "Cancelled job 1: What does the Velmar coupling cost?"
    assert not [e for e in trace.events if e["kind"] == "job_finished"]
    chat.submit("/cancel 1")
    chat.submit("/cancel 9")
    assert shown[-2].startswith("Job 1 was already cancelled") and shown[-1] == "There is no job 9."
    await chat.close()


async def test_replace_stops_the_old_job_and_starts_the_new_one():
    model, _ = scripted(START, ("replace_job", '{"job_id": 1, "question": "What does the Velmar clamp cost?"}'))
    chat, shown, _ = make_chat(model, delay=0.2)
    chat.submit("coupling price?")
    chat.submit("sorry, the clamp")
    await wait_idle(chat)
    assert [j.status for j in chat.runner.jobs.values()] == ["cancelled", "running"]
    assert shown[-1] == ("Cancelled job 1: What does the Velmar coupling cost?\n"
                         "Started job 2: What does the Velmar clamp cost?")
    await chat.close()


async def test_guard_removes_an_invented_price_and_history_forgets_it():
    model, seen = scripted("Sure. It costs $412.50 today.", "Ok.")
    chat, shown, trace = make_chat(model)
    chat.submit("price?")
    await wait_idle(chat)
    assert shown[0] == "Sure." and "412.50" not in " ".join(shown)
    assert [e["figures"] for e in trace.events if e["kind"] == "guard_blocked"] == [["412.5"]]
    chat.submit("ok")
    await wait_idle(chat)
    assert "412.50" not in str(seen[-1])
    await chat.close()


async def test_guard_checks_job_answers_too():
    model, _ = scripted(START)
    chat, shown, _ = make_chat(model)
    chat.runner._agent = make_job_agent(FunctionModel(inventing_job_model))
    chat.submit("price?")
    await asyncio.sleep(0.3)
    assert "412.50" not in " ".join(shown) and "412.50" not in chat.job_list()
    await chat.close()


async def test_model_error_does_not_stop_the_chat():
    model, _ = scripted(START, "Hello.")
    chat, shown, _ = make_chat(model)
    chat._model, good = FunctionModel(stream_function=broken), chat._model
    chat.submit("one")
    await wait_idle(chat)
    assert shown[0].startswith("Sorry")
    chat._model = good
    chat.submit("two")
    await wait_idle(chat)
    assert shown[1].startswith("Started job 1")
    await chat.close()


async def broken(messages, info):
    raise RuntimeError("no network")
    yield ""


@pytest.mark.parametrize("switch", ["state", "guard", "code_answers", "one_call"])
async def test_every_switch_can_be_turned_off(switch):
    # With code_answers off, the second reply is the model relaying the finished job.
    second = "The Velmar coupling costs 1950.35." if switch == "code_answers" else "On it."
    model, _ = scripted(START, second)
    chat, shown, trace = make_chat(model, **{switch: False})
    chat.submit("price?")
    await asyncio.sleep(0.5)
    assert "1950.35" in shown[-1]
    assert not [e for e in trace.events if e["kind"] == "turn_error"]
    await chat.close()


def test_calculator():
    assert round(arithmetic("10 * 7851.40 * (1 - 0.15)"), 2) == 66736.90
    for bad in ("__import__('os')", "2 ** 99", "a + 1"):
        with pytest.raises(ValueError):
            arithmetic(bad)


KNOWN = "price 1950.35, weight_g 9779, lead time 317 hours, part QX-2186"


@pytest.mark.parametrize("sentence", [
    "It costs $1,950.35.", "Part QX-2186 weighs 9779 g (9.78 kg).", "Two of 3 jobs are done.",
    "3 x 1950.35 = 5851.05.", "9779 - 317 = 9462.", "That is about 13.2 days.",
    "The total is 12,046.35: 1950.35 + 9779 + 317.",
])
def test_guard_allows(sentence):
    assert guard.unsupported(sentence, KNOWN) == []


def test_guard_takes_operands_from_the_question():
    assert guard.unsupported("That is 3600.", "typed: 120 times 30", "What is 120 times 30?") == []


async def test_guard_leaves_general_knowledge_alone_but_not_guesses():
    model, _ = scripted("It ended in 1945.", "Maybe 400.")
    chat, shown, _ = make_chat(model)
    chat.submit("When did the second world war end?")
    chat.submit("Give me your best guess.")
    await wait_idle(chat)
    assert shown[0] == "It ended in 1945." and "400" not in shown[1]
    await chat.close()


@pytest.mark.parametrize("sentence", [
    "It costs $1,950.", "Roughly 400 dollars.", "Part QX-9999.", "About 12.99 each.", "It is 5851.05 for three.",
])
def test_guard_blocks(sentence):
    assert guard.unsupported(sentence, KNOWN)
