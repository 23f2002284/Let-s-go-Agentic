# WHY THIS FILE EXISTS:
# Phase 5.3.1 — Parallel Async Tool Execution.
# Demonstrates non-blocking async @tool definitions, concurrency-limited
# asyncio.gather(..., return_exceptions=True), a sequential vs parallel speedup
# benchmark, and a live async LangGraph agent handling partial tool failures.

from __future__ import annotations

import asyncio
import os
import time
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

CHAT_MODEL = "gemini-2.5-flash"
SIMULATED_IO_DELAY_S = 0.6
MAX_CONCURRENT_TOOLS = 3
MAX_STEPS = 4

SYSTEM_PROMPT = """You are a PulseAPI workspace diagnostics agent.
When asked for a workspace health report, call ALL THREE diagnostic tools
(fetch_billing_status, fetch_webhook_health, fetch_rate_limit_usage) in parallel.
If one tool returns a ToolError, report the healthy metrics and clearly note which check failed."""


class AsyncAgentState(TypedDict):
    """Graph state tracking conversation messages and bounded step counter."""

    messages: Annotated[list[AnyMessage], add_messages]
    steps: int


def get_api_key() -> str:
    """Resolve Gemini API key from environment, failing loudly if missing."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    return api_key


def _validate_ws(workspace_id: str) -> str:
    cleaned = workspace_id.strip()
    if not cleaned.startswith("ws_"):
        raise ValueError("workspace_id must start with 'ws_'.")
    return cleaned


@tool
async def fetch_billing_status(workspace_id: str) -> str:
    """Fetch current billing status and monthly invoice standing for a workspace."""
    ws = _validate_ws(workspace_id)
    await asyncio.sleep(SIMULATED_IO_DELAY_S)
    return f"{ws} billing: Pro Plan ($149/mo), status=paid, next_invoice=2026-01-01"


@tool
async def fetch_webhook_health(workspace_id: str) -> str:
    """Fetch recent webhook delivery success rate and Dead Letter Queue count."""
    ws = _validate_ws(workspace_id)
    await asyncio.sleep(SIMULATED_IO_DELAY_S)
    if ws == "ws_broken_webhook":
        raise RuntimeError("Webhook telemetry upstream timed out (504)")
    return f"{ws} webhooks: 99.4% delivery rate, avg_latency=180ms, dlq_count=1"


@tool
async def fetch_rate_limit_usage(workspace_id: str) -> str:
    """Fetch current API rate-limit utilization and HTTP 429 count for a workspace."""
    ws = _validate_ws(workspace_id)
    await asyncio.sleep(SIMULATED_IO_DELAY_S)
    return f"{ws} rate_limits: 410/1500 req/min (27% used), 429_last_24h=0"


ALL_TOOLS = [fetch_billing_status, fetch_webhook_health, fetch_rate_limit_usage]
TOOLS_BY_NAME = {t.name: t for t in ALL_TOOLS}


async def run_tool_benchmark(workspace_id: str) -> None:
    """Compare sequential await vs bounded asyncio.gather across the 3 async tools."""
    print("=== Part 1: Pure Tool Latency Benchmark (3 x 0.6s I/O tools) ===")

    t0 = time.perf_counter()
    seq_results = []
    for t in ALL_TOOLS:
        seq_results.append(await t.ainvoke({"workspace_id": workspace_id}))
    seq_elapsed = time.perf_counter() - t0

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_TOOLS)

    async def invoke_bounded(t):
        async with semaphore:
            return await t.ainvoke({"workspace_id": workspace_id})

    t1 = time.perf_counter()
    par_results = await asyncio.gather(
        *(invoke_bounded(t) for t in ALL_TOOLS),
        return_exceptions=True,
    )
    par_elapsed = time.perf_counter() - t1

    speedup = seq_elapsed / par_elapsed if par_elapsed > 0 else 0.0
    print(f"Sequential: {seq_elapsed:.3f}s | Parallel (asyncio.gather): {par_elapsed:.3f}s | Speedup: {speedup:.2f}x")
    assert len(par_results) == 3 and par_elapsed < seq_elapsed


def build_async_agent(api_key: str):
    """Build an async LangGraph agent whose tools_node executes calls concurrently."""
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).bind_tools(ALL_TOOLS)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_TOOLS)

    async def agent_node(state: AsyncAgentState) -> dict:
        response = await llm.ainvoke(
            [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        )
        return {"messages": [response]}

    async def _run_single_call(call: dict) -> ToolMessage:
        fn = TOOLS_BY_NAME.get(call["name"])
        if fn is None:
            return ToolMessage(
                content=f"ToolError: unknown tool '{call['name']}'",
                tool_call_id=call["id"],
            )
        async with semaphore:
            try:
                result = await fn.ainvoke(call["args"])
                content = str(result)
            except Exception as exc:
                content = f"ToolError: {exc}"
        return ToolMessage(content=content, tool_call_id=call["id"])

    async def tools_node(state: AsyncAgentState) -> dict:
        last_msg = state["messages"][-1]
        if not isinstance(last_msg, AIMessage) or not last_msg.tool_calls:
            return {}

        t0 = time.perf_counter()
        # return_exceptions=True is an extra safety net around _run_single_call
        outputs = await asyncio.gather(
            *(_run_single_call(call) for call in last_msg.tool_calls),
            return_exceptions=True,
        )
        elapsed = time.perf_counter() - t0
        tool_messages = [
            item
            if isinstance(item, ToolMessage)
            else ToolMessage(content=f"ToolError: {item}", tool_call_id="unknown")
            for item in outputs
        ]
        print(f"  [tools_node ran {len(tool_messages)} calls concurrently in {elapsed:.3f}s]")
        return {"messages": tool_messages, "steps": state["steps"] + 1}

    def route(state: AsyncAgentState) -> str:
        last_msg = state["messages"][-1]
        if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
            if state["steps"] >= MAX_STEPS:
                return END
            return "tools"
        return END

    graph = StateGraph(AsyncAgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


async def main() -> None:
    api_key = get_api_key()
    await run_tool_benchmark("ws_alpha99")

    app = build_async_agent(api_key)

    print("\n=== Part 2A: Live Async Agent (Healthy Workspace) ===")
    t0 = time.perf_counter()
    healthy = await app.ainvoke(
        {
            "messages": [HumanMessage(content="Give me a full health report for ws_alpha99.")],
            "steps": 0,
        }
    )
    print(f"Total agent turn time: {time.perf_counter() - t0:.3f}s")
    print(f"A: {healthy['messages'][-1].content}")

    print("\n=== Part 2B: Live Async Agent (Partial Failure Isolation) ===")
    t1 = time.perf_counter()
    partial = await app.ainvoke(
        {
            "messages": [
                HumanMessage(content="Give me a full health report for ws_broken_webhook.")
            ],
            "steps": 0,
        }
    )
    print(f"Total agent turn time: {time.perf_counter() - t1:.3f}s")
    print(f"A: {partial['messages'][-1].content}")


if __name__ == "__main__":
    asyncio.run(main())
