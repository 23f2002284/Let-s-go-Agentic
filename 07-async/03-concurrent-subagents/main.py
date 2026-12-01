# WHY THIS FILE EXISTS:
# Phase 5.3.3 — Concurrent Multi-Agent Workers (Async Orchestrator-Worker).
# An Orchestrator decomposes a goal into 3 specialist subtasks using structured
# output, runs the worker LLM calls both sequentially and concurrently via
# asyncio.gather + Semaphore to measure real speedup, and synthesizes one brief.

from __future__ import annotations

import asyncio
import os
import time
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

CHAT_MODEL = "gemini-2.5-flash"
MAX_CONCURRENT_WORKERS = 3


class WorkerTask(BaseModel):
    """Self-contained subtask delegated by the Orchestrator to a specialist worker."""

    role: str = Field(description="Specialist role name, e.g. 'Security Auditor'.")
    instruction: str = Field(
        description="Complete, self-contained instructions including all context the worker needs."
    )


class OrchestratorPlan(BaseModel):
    """Structured decomposition of the user goal into independent specialist tasks."""

    tasks: list[WorkerTask] = Field(min_length=3, max_length=3)


@dataclass(frozen=True)
class WorkerOutput:
    """Immutable result returned by an isolated worker agent."""

    role: str
    content: str
    elapsed_s: float
    error: str | None = None


def get_api_key() -> str:
    """Resolve Gemini API key from environment, failing loudly if missing."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    return api_key


async def plan_subtasks(
    planner_llm,
    goal: str,
) -> list[WorkerTask]:
    """Ask the Orchestrator to break a goal into 3 parallelizable specialist tasks."""
    plan: OrchestratorPlan = await planner_llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "You are an engineering orchestrator. Break the goal into exactly 3 "
                    "independent, parallelizable specialist subtasks (Security/Auth, "
                    "Webhook Reliability, Cost/Quota). Each instruction must be self-contained."
                )
            ),
            HumanMessage(content=goal),
        ]
    )
    return plan.tasks


async def run_worker(
    worker_llm: ChatGoogleGenerativeAI,
    semaphore: asyncio.Semaphore,
    task: WorkerTask,
) -> WorkerOutput:
    """Execute one specialist worker in isolation under a concurrency semaphore."""
    t0 = time.perf_counter()
    async with semaphore:
        try:
            response = await worker_llm.ainvoke(
                [
                    SystemMessage(
                        content=(
                            f"You are the {task.role}. Produce a crisp 3-bullet "
                            "technical assessment for your assigned area only."
                        )
                    ),
                    HumanMessage(content=task.instruction),
                ]
            )
            return WorkerOutput(
                role=task.role,
                content=str(response.content).strip(),
                elapsed_s=time.perf_counter() - t0,
            )
        except Exception as exc:
            return WorkerOutput(
                role=task.role,
                content="",
                elapsed_s=time.perf_counter() - t0,
                error=str(exc),
            )


async def run_workers_sequential(
    worker_llm: ChatGoogleGenerativeAI,
    tasks: list[WorkerTask],
) -> tuple[list[WorkerOutput], float]:
    """Baseline: run workers one after another."""
    semaphore = asyncio.Semaphore(1)
    t0 = time.perf_counter()
    outputs: list[WorkerOutput] = []
    for task in tasks:
        outputs.append(await run_worker(worker_llm, semaphore, task))
    return outputs, time.perf_counter() - t0


async def run_workers_concurrent(
    worker_llm: ChatGoogleGenerativeAI,
    tasks: list[WorkerTask],
) -> tuple[list[WorkerOutput], float]:
    """Concurrent: dispatch all workers in parallel via asyncio.gather."""
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_WORKERS)
    t0 = time.perf_counter()
    raw_results = await asyncio.gather(
        *(run_worker(worker_llm, semaphore, task) for task in tasks),
        return_exceptions=True,
    )
    elapsed = time.perf_counter() - t0

    outputs: list[WorkerOutput] = []
    for task, item in zip(tasks, raw_results):
        if isinstance(item, WorkerOutput):
            outputs.append(item)
        else:
            outputs.append(
                WorkerOutput(role=task.role, content="", elapsed_s=0.0, error=str(item))
            )
    return outputs, elapsed


async def synthesize_brief(
    llm: ChatGoogleGenerativeAI,
    goal: str,
    worker_outputs: list[WorkerOutput],
) -> str:
    """Merge independent specialist outputs into one executive brief."""
    sections = []
    for out in worker_outputs:
        body = f"FAILED ({out.error})" if out.error else out.content
        sections.append(f"### {out.role}\n{body}")

    combined = "\n\n".join(sections)
    response = await llm.ainvoke(
        [
            SystemMessage(
                content=(
                    "You are a principal engineering lead. Synthesize the 3 specialist "
                    "reports into one concise executive readiness summary (max 6 bullets)."
                )
            ),
            HumanMessage(content=f"Goal: {goal}\n\nSpecialist Reports:\n{combined}"),
        ]
    )
    return str(response.content).strip()


async def main() -> None:
    api_key = get_api_key()
    base_llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    )
    planner_llm = base_llm.with_structured_output(OrchestratorPlan)

    goal = (
        "Prepare a production launch readiness review for migrating our payment service "
        "onto PulseAPI (Pro Plan: $149/mo, 2M events, $0.002/overage, X-Pulse-Key auth, "
        "HMAC-SHA256 webhooks with 5s timeout and 5-step retry to DLQ)."
    )

    print("=== Step 1: Orchestrator Planning ===")
    tasks = await plan_subtasks(planner_llm, goal)
    for idx, task in enumerate(tasks, start=1):
        print(f"  {idx}. [{task.role}] {task.instruction[:80]}...")

    print("\n=== Step 2: Sequential vs Concurrent Subagent Benchmark ===")
    _, seq_time = await run_workers_sequential(base_llm, tasks)
    par_outputs, par_time = await run_workers_concurrent(base_llm, tasks)

    speedup = seq_time / par_time if par_time > 0 else 0.0
    for out in par_outputs:
        status = f"ERR: {out.error}" if out.error else f"OK ({out.elapsed_s:.2f}s)"
        print(f"  - Worker [{out.role}]: {status}")
    print(f"Sequential: {seq_time:.2f}s | Concurrent: {par_time:.2f}s | Speedup: {speedup:.2f}x")

    print("\n=== Step 3: Orchestrator Synthesis ===")
    brief = await synthesize_brief(base_llm, goal, par_outputs)
    print(brief)


if __name__ == "__main__":
    asyncio.run(main())
