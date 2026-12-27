"""Service settings and job cancellation, with a fake model. No API calls."""

import asyncio

import pytest
from pydantic_ai import ModelResponse, ToolCallPart
from pydantic_ai.models.function import FunctionModel

from harness.jobs import JobRunner
from harness.service import Service, ServiceConfig, ServiceError
from harness.trace import Trace


def endless_searcher(messages, info):
    """A model that keeps calling a tool until it has done so ten times."""
    if len(messages) > 20:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"found": True, "answer": "done"})])
    return ModelResponse(parts=[ToolCallPart("search_parts", {"query": "Velmar"}),
                                ToolCallPart("search_parts", {"query": "Brask"})])


def make_runner(delay=0.05):
    trace, ended = Trace(), []

    async def on_done(job):
        ended.append(job.id)

    service = Service(trace, ServiceConfig(default_delay=delay))
    return JobRunner(service, trace, on_done, FunctionModel(endless_searcher)), trace, ended


async def test_cancelled_job_makes_no_more_tool_calls_and_never_reports():
    runner, trace, ended = make_runner()
    stopped, kept = runner.start("a"), runner.start("b")
    await asyncio.sleep(0.12)
    assert runner.cancel(stopped.id)
    at_cancel = sum(e["kind"] == "tool_call" and e["job"] == stopped.id for e in trace.events)
    await kept.task
    await asyncio.sleep(0.1)
    after = sum(e["kind"] == "tool_call" and e["job"] == stopped.id for e in trace.events)
    assert at_cancel == after > 0
    assert ended == [kept.id]
    assert not runner.cancel(stopped.id) and not runner.cancel(kept.id) and not runner.cancel(99)


async def test_four_jobs_overlap():
    runner, trace, ended = make_runner()
    for _ in range(4):
        runner.start("q")
    await asyncio.sleep(0.1)
    assert len(runner.running()) == 4
    await asyncio.gather(*(j.task for j in runner.jobs.values()))
    assert sorted(ended) == [1, 2, 3, 4]


async def test_delay_and_failure_are_settings():
    trace = Trace()
    service = Service(trace, ServiceConfig(default_delay=0, delay={"get_specs": 0.1}, fail={"get_stock": 1.0}))
    part = service.parts["Orsk filter"]["part_id"]
    start = trace.now()
    assert (await service.call(1, "get_specs", part_id=part))["weight_g"] == service.parts["Orsk filter"]["weight_g"]
    assert trace.now() - start >= 0.09
    with pytest.raises(ServiceError):
        await service.call(1, "get_stock", part_id=part)


async def test_search_handles_typos_and_lists_everything():
    service = Service(Trace(), ServiceConfig(default_delay=0))
    assert (await service.call(1, "search_parts", query="velmer clamp"))["matches"][0]["name"] == "Velmar clamp"
    assert len((await service.call(1, "search_parts", query=""))["matches"]) == 12
