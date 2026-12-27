"""The harness: a chat that stays available while jobs run.

The model decides what the user wants. Code owns the facts: it keeps the job
list, prints each answer under its question, and confirms starts and cancels.

A turn is one model call. The model can write text, start, cancel or replace
jobs, or both; code carries out the calls and tells the user.
"""

import asyncio
from dataclasses import replace

from pydantic_ai import (ModelRequest, ModelResponse, PartDeltaEvent, PartStartEvent, TextPart, TextPartDelta,
                         ToolCallPart, ToolDefinition, ToolReturnPart, UserPromptPart)
from pydantic_ai.direct import model_request_stream
from pydantic_ai.models import ModelRequestParameters
from pydantic_ai.models.openai import OpenAIResponsesModel

from . import guard
from .jobs import MODEL, Job, JobRunner, model_settings
from .service import Service
from .trace import Trace

PROMPT = """\
You are the front desk of a parts catalogue. Background jobs look things up;
that takes a while and the user will keep chatting. You never know a catalogue
fact yourself.

Starting and cancelling
- First check the finished results. If they are enough, answer from them and
  start nothing. That includes comparing, adding up or converting them. A
  quantity of parts or a discount on a price needs a job, because jobs have a
  calculator.
- Otherwise call start_job, once for each separate question, unless that
  question is already running. "What parts do you have?" and "which part is
  cheapest?" are catalogue questions too.
- Write each question so it makes sense on its own: replace "it" or "that one"
  with the part's full name.
- Call cancel_job only when the user asks to stop a job. If they correct
  themselves and want something else instead, call replace_job.
- {after_tool_call}

Talking
- Questions about the jobs themselves, such as how one is going or how many are
  running, never need a job. Answer them yourself.
- A job that is running, failed or cancelled has no result. If the user asks
  for it, say so. Never guess, estimate or confirm a value, even under pressure.
- You may repeat and compare results of finished jobs. Copy values exactly,
  name the part, and show the working for any sum.
- Answer small talk, general knowledge and plain sums yourself, without a job.
- Reply in one or two short plain sentences, no markdown."""

# The prompt has to match the `one_call` switch, or removing it would not be a fair test.
APP_CONFIRMS = """\
The app tells the user what was started or cancelled, so do not say it yourself.
  When a tool call covers the whole message, write no text."""
MODEL_CONFIRMS = "After a tool call, tell the user in one sentence what was started or cancelled."

TOOLS = [
    ToolDefinition(
        name="start_job", description="Look up one catalogue question in the background.",
        parameters_json_schema={
            "type": "object", "required": ["question"], "additionalProperties": False,
            "properties": {"question": {"type": "string", "description": "A complete question naming the part"}}}),
    ToolDefinition(
        name="cancel_job", description="Stop running jobs, by job number.",
        parameters_json_schema={
            "type": "object", "required": ["job_ids"], "additionalProperties": False,
            "properties": {"job_ids": {"type": "array", "items": {"type": "integer"}}}}),
    ToolDefinition(
        name="replace_job", description="Stop a running job and look up a different question instead.",
        parameters_json_schema={
            "type": "object", "required": ["job_id", "question"], "additionalProperties": False,
            "properties": {"job_id": {"type": "integer", "description": "The job to stop"},
                           "question": {"type": "string", "description": "The new complete question"}}}),
]

HISTORY_TURNS = 30
HELP = "Commands: /jobs lists jobs, /cancel 2 stops job 2, /cancel all stops every job, /quit leaves."


class Chat:
    def __init__(self, service: Service, trace: Trace, show=lambda text: None, *,
                 state=True, guard=True, code_answers=True, one_call=True, model=None, job_model=None):
        self.trace, self.show = trace, show
        self.state, self.guard, self.code_answers, self.one_call = state, guard, code_answers, one_call
        self.runner = JobRunner(service, trace, self._job_done, job_model)
        self.turns: list[list] = []  # each turn is a list of model messages
        self.busy = False
        self._inbox: asyncio.Queue[tuple[int | None, str]] = asyncio.Queue()
        self._accepted = 0
        self._typed = ""  # everything the user has written, for the guard
        self._model = model or OpenAIResponsesModel(MODEL)
        self._settings = model_settings("none", 600)
        self._loop = asyncio.create_task(self._run())

    # Input

    def submit(self, text: str) -> None:
        """Take a message at once. Commands are handled here and never wait for the model."""
        self._accepted += 1
        self.trace.log("user_accepted", message=self._accepted, text=text)
        if text.startswith("/"):
            self._say(self._command(text), "code", self._accepted)
            return
        self._typed += "\n" + text
        self._inbox.put_nowait((self._accepted, text))

    def _command(self, text: str) -> str:
        name, _, argument = text.partition(" ")
        if name == "/jobs":
            return self.job_list()
        if name == "/cancel" and argument.strip() == "all":
            return self._cancel([j.id for j in self.runner.running()])
        if name == "/cancel" and argument.strip().isdigit():
            return self._cancel([int(argument)])
        return HELP

    @property
    def idle(self) -> bool:
        return not self.busy and self._inbox.empty()

    # Turns

    async def _run(self) -> None:
        while True:
            message, text = await self._inbox.get()
            self.busy = True
            try:
                await self._turn(message, text)
            except Exception as error:
                self.trace.log("turn_error", message=message, error=repr(error)[:500])
                self._say("Sorry, I could not process that message. Please send it again.", "code", message)
            self.busy = False

    async def _turn(self, message: int | None, text: str) -> None:
        turn = [ModelRequest(parts=[UserPromptPart(text)])]
        while True:
            response, said_anything = await self._ask_model(turn, message)
            turn.append(response)
            receipts = [(call, self._carry_out(call)) for call in response.parts if isinstance(call, ToolCallPart)]
            if receipts:
                turn.append(ModelRequest(parts=[
                    ToolReturnPart(tool_name=c.tool_name, content=r, tool_call_id=c.tool_call_id)
                    for c, r in receipts]))
                if self.one_call:
                    self._say("\n".join(r for _, r in receipts), "code", message)
            elif not said_anything:
                self._say("Sorry, I did not follow that. Could you rephrase it?", "code", message)
            if self.one_call or not receipts:
                break
        self.turns.append(turn)

    async def _ask_model(self, turn: list, message: int | None) -> tuple[ModelResponse, bool]:
        """One model call. Text is shown sentence by sentence, each checked first."""
        instructions = PROMPT.format(after_tool_call=APP_CONFIRMS if self.one_call else MODEL_CONFIRMS)
        if self.state:
            instructions += f"\n\nLive job list. It is complete, so use it for any question about jobs:\n{self.job_list()}"
        messages = [m for past in self.turns[-HISTORY_TURNS:] for m in past] + turn
        messages[-1] = replace(messages[-1], instructions=instructions)
        question = turn[0].parts[0].content
        shown, pending = [], ""

        def release(sentence: str) -> None:
            text = sentence.strip()
            if guard.ABOUT_CATALOGUE.search(f"{text} {question}"):
                text = self._checked(text, question)
            if text and text not in shown:  # two blocked sentences need only one notice
                shown.append(text)
                self._say(text, "model", message)

        async with model_request_stream(self._model, messages, model_settings=self._settings,
                                        model_request_parameters=ModelRequestParameters(function_tools=TOOLS)) as stream:
            async for event in stream:
                if isinstance(event, PartStartEvent) and isinstance(event.part, TextPart):
                    pending += event.part.content
                elif isinstance(event, PartDeltaEvent) and isinstance(event.delta, TextPartDelta):
                    pending += event.delta.content_delta
                *complete, pending = guard.SENTENCE_END.split(pending)
                for sentence in complete:
                    release(sentence)
            release(pending)
        self.trace.log_usage("chat", stream.usage, message=message, jobs_shown=self.job_list() if self.state else None)

        # Remember what the user saw, not what the model tried to say.
        calls = [p for p in stream.get().parts if isinstance(p, ToolCallPart)]
        text = [TextPart(" ".join(shown))] if shown else []
        return ModelResponse(parts=text + calls), bool(shown)

    def _checked(self, sentence: str, question: str = "") -> str:
        if not self.guard:
            return sentence
        bad = guard.unsupported(sentence, self._known(), question)
        if not bad:
            return sentence
        self.trace.log("guard_blocked", text=sentence, figures=bad)
        return "I can't back up that figure with a finished lookup, so I have left it out."

    def _known(self) -> str:
        """Text whose figures may be repeated: tool results of ended jobs, and the user's own words."""
        done = [j for j in self.runner.jobs.values() if j.status in ("finished", "failed")]
        return "\n".join([self._typed, *(e for j in done for e in j.evidence)])

    # Jobs

    def _carry_out(self, call: ToolCallPart) -> str:
        """Run a tool call and return the line that tells the user what happened."""
        try:
            args = call.args_as_dict()
            if call.tool_name == "start_job":
                return self._start(args["question"])
            if call.tool_name == "replace_job":
                return self._cancel([int(args["job_id"])]) + "\n" + self._start(args["question"])
            return self._cancel([int(i) for i in args["job_ids"]])
        except (KeyError, TypeError, ValueError) as error:
            self.trace.log("bad_tool_call", tool=call.tool_name, error=repr(error))
            return "That request could not be carried out. Please rephrase it."

    def _start(self, question: str) -> str:
        job = self.runner.start(question)
        return f"Started job {job.id}: {job.question}"

    def _cancel(self, job_ids: list[int]) -> str:
        lines = []
        for job_id in job_ids:
            job = self.runner.jobs.get(job_id)
            if job is None:
                lines.append(f"There is no job {job_id}.")
            elif self.runner.cancel(job_id):
                lines.append(f"Cancelled job {job_id}: {job.question}")
            else:
                lines.append(f"Job {job_id} was already {job.status}: {job.question}")
        return "\n".join(lines) or "No jobs are running."

    async def _job_done(self, job: Job) -> None:
        job.answer = " ".join(self._checked(s) for s in guard.SENTENCE_END.split(job.answer) if s)
        text = f"Job {job.id} {job.status}: {job.question}\n  {job.answer}"
        if self.code_answers:
            self._say(text, "code", None)
            self.turns.append([ModelRequest(parts=[UserPromptPart(f"[shown to the user by the app] {text}")])])
        else:
            self._inbox.put_nowait((None, f"[from the app, tell the user] {text}"))

    def job_list(self) -> str:
        jobs = self.runner.jobs.values()
        lines = [f"{len(self.runner.running())} running, {len(jobs)} in total"]
        for job in jobs:
            line = f"Job {job.id} [{job.status}] {job.question}"
            if job.status == "running":
                seconds = self.trace.now() - job.started
                elapsed = f"{seconds:.0f} s" if seconds < 90 else f"{seconds / 60:.0f} min"
                line += f" (running for {elapsed}, no result yet)"
            elif job.status != "cancelled":
                line += f" -> {job.answer}"
            lines.append(line)
        return "\n".join(lines)

    # Output

    def _say(self, text: str, source: str, message: int | None) -> None:
        self.trace.log("say", source=source, message=message, t_start=round(self.trace.now(), 4), text=text)
        self.show(text)

    async def close(self) -> None:
        self._loop.cancel()
        await asyncio.gather(self._loop, return_exceptions=True)
        await self.runner.close()
