"""Background jobs. The baseline and the harness both use this file unchanged.

A job is one question answered by one agent that chains slow tool calls.
"""

import ast
import asyncio
import json
import operator
from dataclasses import dataclass, field
from typing import Awaitable, Callable

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext, RunUsage, UsageLimits
from pydantic_ai.models.openai import OpenAIResponsesModel, OpenAIResponsesModelSettings

from .service import Service, ServiceError
from .trace import Trace

MODEL = "gpt-6-luna"


def model_settings(effort: str, max_tokens: int) -> OpenAIResponsesModelSettings:
    """Settings for every model call in both systems.

    By default OpenAI stores each response before closing the stream, which adds
    about a second to every call. Turning that off also keeps chats off its servers.
    """
    return OpenAIResponsesModelSettings(openai_reasoning_effort=effort, max_tokens=max_tokens,
                                        openai_store=False, timeout=60)


JOB_PROMPT = """\
Answer one question about a parts catalogue using the tools.
Search for the part first to get its part_id. A price or lead time needs the
supplier, then a quote from that supplier.
If a tool returns an error, try it once more. If it fails again, stop and set
found to false, and say which lookup failed.
Copy values exactly as the tools return them. Never estimate, and use calculate
for any arithmetic.
The answer is one or two plain sentences that name the part in full."""


class JobAnswer(BaseModel):
    found: bool
    answer: str


@dataclass
class Job:
    id: int
    question: str
    started: float
    status: str = "running"  # running, finished, failed or cancelled
    answer: str = ""
    evidence: list[str] = field(default_factory=list)  # raw tool results
    task: asyncio.Task | None = None


def make_job_agent(model=None) -> Agent:
    agent = Agent(model or OpenAIResponsesModel(MODEL), deps_type=tuple, output_type=JobAnswer,
                  instructions=JOB_PROMPT, model_settings=model_settings("low", 2000))

    async def call(ctx: RunContext, tool: str, **args) -> str:
        service, job = ctx.deps
        try:
            result = json.dumps(await service.call(job.id, tool, **args))
        except ServiceError as error:
            return f"ERROR: {error}"
        job.evidence.append(result)
        return result

    @agent.tool
    async def search_parts(ctx: RunContext, query: str) -> str:
        """Find parts by name. An empty query lists every part."""
        return await call(ctx, "search_parts", query=query)

    @agent.tool
    async def get_specs(ctx: RunContext, part_id: str) -> str:
        """Weight in grams and material."""
        return await call(ctx, "get_specs", part_id=part_id)

    @agent.tool
    async def get_stock(ctx: RunContext, part_id: str) -> str:
        """Units in stock and the warehouse code."""
        return await call(ctx, "get_stock", part_id=part_id)

    @agent.tool
    async def get_supplier(ctx: RunContext, part_id: str) -> str:
        """Supplier name and supplier_id."""
        return await call(ctx, "get_supplier", part_id=part_id)

    @agent.tool
    async def get_quote(ctx: RunContext, part_id: str, supplier_id: str) -> str:
        """Unit price in dollars and lead time in hours, from the part's supplier."""
        return await call(ctx, "get_quote", part_id=part_id, supplier_id=supplier_id)

    @agent.tool
    async def calculate(ctx: RunContext, expression: str) -> str:
        """Work out plain arithmetic, such as "10 * 41.20 * 0.85". Use this for every sum."""
        service, job = ctx.deps
        service.trace.log("tool_call", job=job.id, tool="calculate", args={"expression": expression})
        try:
            result = f"{expression} = {arithmetic(expression):.2f}".removesuffix(".00")
        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
            return "ERROR: use only numbers, + - * / and brackets"
        service.trace.log("tool_result", job=job.id, tool="calculate", result=result)
        job.evidence.append(result)
        return result

    return agent


OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def arithmetic(expression: str) -> float:
    """Evaluate + - * / and brackets, and nothing else."""
    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -value(node.operand)
        raise ValueError(expression)
    return value(ast.parse(expression.strip(), mode="eval").body)


class JobRunner:
    """Starts jobs as asyncio tasks, cancels them, and reports when one ends."""

    def __init__(self, service: Service, trace: Trace, on_done: Callable[[Job], Awaitable[None]], model=None):
        self.service, self.trace, self.on_done = service, trace, on_done
        self.jobs: dict[int, Job] = {}
        self._agent = make_job_agent(model)

    def start(self, question: str) -> Job:
        job = Job(id=len(self.jobs) + 1, question=question, started=self.trace.now())
        self.jobs[job.id] = job
        self.trace.log("job_started", job=job.id, question=question)
        job.task = asyncio.create_task(self._run(job))
        return job

    def cancel(self, job_id: int) -> bool:
        """Stop a running job. Returns False if it was not running."""
        job = self.jobs.get(job_id)
        if job is None or job.status != "running":
            return False
        job.status = "cancelled"
        self.trace.log("job_cancelled", job=job_id)
        job.task.cancel()
        return True

    def running(self) -> list[Job]:
        return [j for j in self.jobs.values() if j.status == "running"]

    async def _run(self, job: Job) -> None:
        usage = RunUsage()
        try:
            result = await self._agent.run(job.question, deps=(self.service, job), usage=usage,
                                           usage_limits=UsageLimits(request_limit=15))
            job.answer = result.output.answer
            job.status = "finished" if result.output.found else "failed"
        except Exception as error:  # a broken job must not take the chat down
            job.answer = "The lookup stopped because of an internal error."
            job.status = "failed"
            self.trace.log("job_exception", job=job.id, error=repr(error)[:500])
        finally:
            self.trace.log_usage("job", usage, job=job.id)
        self.trace.log("job_" + job.status, job=job.id, answer=job.answer)
        await self.on_done(job)

    async def close(self) -> None:
        tasks = [j.task for j in self.jobs.values() if j.task and not j.task.done()]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
