"""Baseline: a plain Pydantic AI chat loop with the slow lookup moved to a task.

The loop is the usual one: read a line, run the agent, print the reply, repeat.
The only change is that the lookup tool returns at once and its result arrives
later as another message for the agent. `cancel_job` is included because an
asyncio task gives us that for free, and without it the baseline could never
pass a cancel test.
"""

import asyncio

from pydantic_ai import Agent, AgentRunResultEvent, PartDeltaEvent, PartStartEvent, TextPart, TextPartDelta
from pydantic_ai.models.openai import OpenAIResponsesModel, OpenAIResponsesModelSettings

from .jobs import MODEL, Job, JobRunner
from .service import Service
from .trace import Trace

PROMPT = """\
You are a helpful assistant for a parts catalogue. Use start_job to look
something up. It runs in the background and you will get a message when it
finishes. Use cancel_job to stop one. Reply in one or two plain sentences."""


class BaselineChat:
    def __init__(self, service: Service, trace: Trace, show=lambda text: None):
        self.trace, self.show = trace, show
        self.runner = JobRunner(service, trace, self._job_done)
        self.history = []
        self.busy = False
        self._inbox: asyncio.Queue[tuple[str, str]] = asyncio.Queue()
        self._accepted = 0
        self._agent = Agent(OpenAIResponsesModel(MODEL), instructions=PROMPT,
                            model_settings=OpenAIResponsesModelSettings(
                                openai_reasoning_effort="none", max_tokens=600, timeout=60))
        self._agent.tool_plain(self.start_job)
        self._agent.tool_plain(self.cancel_job)
        self._loop = asyncio.create_task(self._run())

    async def start_job(self, question: str) -> str:
        """Start a background job that answers one question about the parts catalogue."""
        return f"Job {self.runner.start(question).id} started in the background."

    async def cancel_job(self, job_id: int) -> str:
        """Cancel a background job."""
        return "Cancelled." if self.runner.cancel(job_id) else "That job is not running."

    def submit(self, text: str) -> None:
        """The user pressed enter. The line waits here until the loop reads it."""
        self._inbox.put_nowait(("user", text))

    async def _job_done(self, job: Job) -> None:
        self._inbox.put_nowait(("job", f"[background job {job.id} {job.status}] {job.answer}"))

    @property
    def idle(self) -> bool:
        return not self.busy and self._inbox.empty()

    async def _run(self) -> None:
        while True:
            source, text = await self._inbox.get()
            self.busy = True
            message = None
            if source == "user":
                self._accepted += 1
                message = self._accepted
                self.trace.log("user_accepted", message=message, text=text)
            try:
                await self._turn(text, message)
            except Exception as error:
                self.trace.log("turn_error", message=message, error=repr(error)[:500])
                self.show("Sorry, something went wrong with that message.")
            self.busy = False

    async def _turn(self, text: str, message: int | None) -> None:
        said, started = "", None

        def flush() -> None:
            nonlocal said, started
            if said.strip():
                self.trace.log("say", source="model", message=message, t_start=started, text=said)
                self.show(said)
            said, started = "", None

        async with self._agent.run_stream_events(text, message_history=self.history) as events:
            async for event in events:
                chunk = ""
                if isinstance(event, PartStartEvent):
                    flush()
                    if isinstance(event.part, TextPart):
                        chunk = event.part.content
                elif isinstance(event, PartDeltaEvent) and isinstance(event.delta, TextPartDelta):
                    chunk = event.delta.content_delta
                elif isinstance(event, AgentRunResultEvent):
                    self.history = event.result.all_messages()
                    self.trace.log_usage("chat", event.result.usage, message=message)
                if chunk:
                    if started is None:
                        started = round(self.trace.now(), 4)
                    said += chunk
        flush()

    async def close(self) -> None:
        self._loop.cancel()
        await asyncio.gather(self._loop, return_exceptions=True)
        await self.runner.close()
