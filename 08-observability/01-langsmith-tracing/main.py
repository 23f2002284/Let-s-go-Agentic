# WHY THIS FILE EXISTS:
# Phase 5.4.1 — LangSmith Tracing for an Existing Agent.
# Configures LangSmith environment variables BEFORE importing LangChain/LangGraph,
# wraps our Trajectory-Eval PulseAPI agent with @traceable, tags, and metadata,
# and flushes tracers cleanly before exit so every run tree reaches LangSmith.

from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

# IMPORTANT: Load .env and set tracing env vars BEFORE importing langchain/langgraph
# so the global tracer initializes with tracing enabled.
load_dotenv()
os.environ.setdefault("LANGSMITH_TRACING", "true")
os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
os.environ.setdefault("LANGSMITH_PROJECT", "agentic-concepts-phase5")

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage  # noqa: E402
from langchain_core.tracers.langchain import wait_for_all_tracers  # noqa: E402
from langsmith import traceable  # noqa: E402
from langsmith.run_helpers import get_current_run_tree  # noqa: E402

TRAJ_DIR = Path(__file__).resolve().parent.parent.parent / "06-evaluation" / "03-trajectory-eval"
_spec = importlib.util.spec_from_file_location("traj_agent_module", TRAJ_DIR / "main.py")
assert _spec and _spec.loader
traj_agent = importlib.util.module_from_spec(_spec)
sys.modules["traj_agent_module"] = traj_agent
_spec.loader.exec_module(traj_agent)


def verify_langsmith_env() -> bool:
    """Check if a LangSmith API key is configured, warning loudly if absent."""
    has_key = bool(os.getenv("LANGSMITH_API_KEY") or os.getenv("LANGCHAIN_API_KEY"))
    if not has_key:
        print(
            "[WARN] LANGSMITH_API_KEY not found in .env — running with local trace summary only."
        )
    else:
        print(
            f"[LangSmith] Tracing enabled -> project='{os.environ['LANGSMITH_PROJECT']}'"
        )
    return has_key


@traceable(name="pulseapi_support_workflow", run_type="chain")
def run_traced_support_query(app, question: str, workspace_id: str) -> dict:
    """Execute the LangGraph agent inside a named, tagged LangSmith parent trace."""
    t0 = time.perf_counter()
    result = app.invoke(
        {"messages": [HumanMessage(content=question)], "steps": 0},
        config={
            "run_name": "pulseapi-langgraph-agent",
            "tags": ["phase-5.4", "pulseapi", "langgraph"],
            "metadata": {
                "workspace_id": workspace_id,
                "prompt_version": "v2_strict",
                "env": "local-dev",
            },
        },
    )
    elapsed_s = time.perf_counter() - t0

    run_tree = get_current_run_tree()
    run_id = str(run_tree.id) if run_tree else "local-only"
    run_url = run_tree.get_url() if run_tree else None

    return {
        "messages": result["messages"],
        "steps": result["steps"],
        "elapsed_s": elapsed_s,
        "run_id": run_id,
        "run_url": run_url,
    }


def print_local_span_summary(trace_result: dict) -> None:
    """Render a concise local execution tree alongside the LangSmith run metadata."""
    print(f"\nRun ID: {trace_result['run_id']} | Elapsed: {trace_result['elapsed_s']:.2f}s")
    if trace_result["run_url"]:
        print(f"LangSmith URL: {trace_result['run_url']}")

    print("Local Span Trace:")
    for idx, msg in enumerate(trace_result["messages"], start=1):
        if isinstance(msg, HumanMessage):
            print(f"  {idx}. [Human] {msg.content}")
        elif isinstance(msg, AIMessage) and msg.tool_calls:
            calls = ", ".join(f"{c['name']}({c['args']})" for c in msg.tool_calls)
            print(f"  {idx}. [LLM -> ToolCall] {calls}")
        elif isinstance(msg, ToolMessage):
            preview = str(msg.content).replace("\n", " ")[:75]
            print(f"  {idx}. [Tool Output] {preview}")
        elif isinstance(msg, AIMessage):
            print(f"  {idx}. [LLM Final] {msg.content}")


def main() -> None:
    api_key = traj_agent.get_api_key()
    has_langsmith = verify_langsmith_env()

    # Reuse the deterministic workspace stub from 5.2.3
    traj_agent.unit_tools._fetch_workspace_record = lambda ws_id: {
        "ws_alpha99": {"plan": "Pro", "monthly_limit": 2_000_000, "status": "active"}
    }.get(ws_id)

    app = traj_agent.build_agent(api_key)
    question = (
        "Check workspace ws_alpha99 and calculate its overage cost if it sent "
        "2,350,000 events at $0.002 per extra event."
    )

    trace_result = run_traced_support_query(app, question, workspace_id="ws_alpha99")

    # Ensure background LangSmith upload finishes before Python exits.
    if has_langsmith:
        wait_for_all_tracers()

    print_local_span_summary(trace_result)


if __name__ == "__main__":
    main()
