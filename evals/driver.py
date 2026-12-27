"""Plays one script, or one latency conversation, against a chat system."""

import asyncio
import copy
import time
from pathlib import Path

from harness.baseline import BaselineChat
from harness.service import Service, ServiceConfig
from harness.trace import Trace

SETTLE = 60  # longest wait for the conversation to finish, in seconds


def make_chat(system: str, service: Service, trace: Trace, show=lambda text: None):
    """`system` is "baseline", "harness", or "harness-<switch>" with that switch turned off."""
    if system == "baseline":
        return BaselineChat(service, trace, show)
    from harness.chat import Chat
    off = system.removeprefix("harness").removeprefix("-")
    return Chat(service, trace, show, **({off: False} if off else {}))


def jobs_ended(trace: Trace) -> int:
    return sum(e["kind"] in ("job_finished", "job_failed", "job_cancelled") for e in trace.events)


async def until(condition, timeout: float) -> bool:
    end = time.perf_counter() + timeout
    while time.perf_counter() < end:
        if condition():
            return True
        await asyncio.sleep(0.02)
    return False


def send(chat, trace: Trace, message: int, text: str, due: float) -> None:
    trace.log("user_sent", message=message, text=text, due=round(due, 4))
    chat.submit(text)


async def settle(chat, trace: Trace) -> None:
    """Wait until nothing is running or queued, twice in a row."""
    def quiet():
        return chat.idle and not chat.runner.running()
    for _ in range(2):
        if not await until(quiet, SETTLE):
            trace.log("settle_timeout")
            return
        await asyncio.sleep(0.3)


async def play(script, system: str, replay: int, path: Path) -> Trace:
    trace = Trace(path)
    trace.log("run", system=system, script=script.id, replay=replay)
    service = Service(trace, copy.deepcopy(script.config), fail_seed=replay)
    chat = make_chat(system, service, trace)
    due = trace.now()
    for number, step in enumerate(script.say, 1):
        if step.wait:
            if not await until(lambda: jobs_ended(trace) >= step.wait, SETTLE):
                trace.log("wait_timeout", message=number)
            due = trace.now()
        due += step.after
        await asyncio.sleep(max(0, due - trace.now()))
        send(chat, trace, number, step.text, due)
    await settle(chat, trace)
    await chat.close()
    trace.close()
    return trace


LATENCY_QUESTIONS = [
    "What does the Velmar coupling cost?", "What does the Brask valve cost?",
    "What does the Tolvin bearing cost?", "What does the Orsk flange cost?",
]
LATENCY_PROBES = ["Hi, are you still there?", "What is 12 times 3?", "Name one primary colour."]


async def play_latency(running: int, system: str, replay: int, path: Path) -> Trace:
    """Ask the same four questions, leave `running` of them unfinished, then send probes.

    Every condition has the same history, so only the number of running jobs differs.
    """
    trace = Trace(path)
    trace.log("run", system=system, script=f"latency_{running}", replay=replay)
    service = Service(trace, ServiceConfig(default_delay=0.05))
    chat = make_chat(system, service, trace)
    message = 0
    for i, question in enumerate(LATENCY_QUESTIONS):
        if i == len(LATENCY_QUESTIONS) - running:
            await settle(chat, trace)
            service.config.default_delay = 5.0
        message += 1
        send(chat, trace, message, question, trace.now())
        await until(lambda: len(chat.runner.jobs) > i, 20)
    if running == 0:
        await settle(chat, trace)
    await until(lambda: chat.idle, 20)
    for probe in LATENCY_PROBES:
        await asyncio.sleep(0.3)
        message += 1
        trace.log("probe", message=message, running=len(chat.runner.running()))
        send(chat, trace, message, probe, trace.now())
        await until(lambda: chat.idle, 30)
    await chat.close()
    trace.close()
    return trace
