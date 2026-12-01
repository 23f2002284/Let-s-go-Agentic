# WHY THIS FILE EXISTS:
# Phase 5.2.3 — Agent Trajectory Evaluation.
# Runs a bounded LangGraph tool-using agent, extracts the full tool-call trace
# (names + arguments), and scores Exact, In-Order, and Subset matches plus
# argument propagation and step budgets.

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Callable, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

UNIT_TOOLS_DIR = Path(__file__).resolve().parent.parent / "01-unit-testing-tools"
if str(UNIT_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(UNIT_TOOLS_DIR))

import tools as unit_tools  # noqa: E402
from tools import calculate_overage_cost, lookup_workspace_plan, read_doc_snippet  # noqa: E402

CHAT_MODEL = "gemini-2.5-flash"
MAX_STEPS = 5

AGENT_SYSTEM_PROMPT = """You are a precise PulseAPI support agent.
Use your tools whenever you need workspace data, doc snippets, or overage math.
Never guess a workspace plan limit or calculate overages manually when tools exist.
For general web knowledge unrelated to PulseAPI files or workspaces, answer directly."""


class AgentState(TypedDict):
    """Graph state tracking messages and bounded step count."""

    messages: Annotated[list[AnyMessage], add_messages]
    steps: int


@dataclass(frozen=True)
class TrajectoryCase:
    """Single trajectory evaluation test case with expected trace & arg checks."""

    label: str
    prompt: str
    expected_tools: list[str]
    mode: str = "exact"  # "exact" | "in_order" | "subset"
    max_tool_calls: int = 3
    arg_check: Callable[[list[dict]], bool] = field(default=lambda _calls: True)


def get_api_key() -> str:
    """Resolve Gemini API key from environment, failing loudly if missing."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    return api_key


def match_exact(actual: list[str], expected: list[str]) -> bool:
    return actual == expected


def match_in_order(actual: list[str], expected: list[str]) -> bool:
    it = iter(actual)
    return all(tool_name in it for tool_name in expected)


def match_subset(actual: list[str], expected: list[str]) -> bool:
    return set(expected).issubset(set(actual))


def score_trajectory(actual_calls: list[dict], case: TrajectoryCase) -> dict:
    """Evaluate actual tool calls against exact/in-order/subset modes and budgets."""
    actual_names = [call["name"] for call in actual_calls]
    modes = {
        "exact": match_exact(actual_names, case.expected_tools),
        "in_order": match_in_order(actual_names, case.expected_tools),
        "subset": match_subset(actual_names, case.expected_tools),
    }
    within_budget = len(actual_calls) <= case.max_tool_calls
    args_ok = case.arg_check(actual_calls)
    passed = modes[case.mode] and within_budget and args_ok
    return {
        "actual_names": actual_names,
        "modes": modes,
        "within_budget": within_budget,
        "args_ok": args_ok,
        "passed": passed,
    }


def build_agent(api_key: str):
    """Build a bounded LangGraph agent using the deterministic tools from 5.2.1."""
    agent_tools = [calculate_overage_cost, lookup_workspace_plan, read_doc_snippet]
    tools_by_name = {t.name: t for t in agent_tools}
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).bind_tools(agent_tools)

    def agent_node(state: AgentState) -> dict:
        response = llm.invoke([SystemMessage(content=AGENT_SYSTEM_PROMPT), *state["messages"]])
        return {"messages": [response]}

    def tools_node(state: AgentState) -> dict:
        last_msg = state["messages"][-1]
        if not isinstance(last_msg, AIMessage) or not last_msg.tool_calls:
            return {}

        outputs: list[ToolMessage] = []
        for call in last_msg.tool_calls:
            fn = tools_by_name.get(call["name"])
            if fn is None:
                result = f"Error: unknown tool '{call['name']}'"
            else:
                try:
                    result = fn.invoke(call["args"])
                except Exception as exc:
                    result = f"ToolError: {exc}"
            outputs.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
        return {"messages": outputs, "steps": state["steps"] + 1}

    def route(state: AgentState) -> str:
        last_msg = state["messages"][-1]
        if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
            if state["steps"] >= MAX_STEPS:
                return END
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


def extract_tool_calls(messages: list[AnyMessage]) -> list[dict]:
    """Extract ordered tool-call dicts ({name, args}) from graph message history."""
    calls: list[dict] = []
    for msg in messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                calls.append({"name": call["name"], "args": call["args"]})
    return calls


def main() -> None:
    api_key = get_api_key()

    # Stub the external workspace API seam deterministically for evaluation.
    mock_workspaces = {
        "ws_alpha99": {"plan": "Pro", "monthly_limit": 2_000_000, "status": "active"}
    }
    unit_tools._fetch_workspace_record = lambda ws_id: mock_workspaces.get(ws_id)

    app = build_agent(api_key)

    cases = [
        TrajectoryCase(
            label="Case 1: Zero-Tool Direct Knowledge",
            prompt="What does HTTP 429 mean in general web APIs? Reply in one sentence.",
            expected_tools=[],
            mode="exact",
            max_tool_calls=0,
        ),
        TrajectoryCase(
            label="Case 2: Single-Tool Doc Lookup",
            prompt="Read the opening snippet of webhooks.txt and state the delivery timeout.",
            expected_tools=["read_doc_snippet"],
            mode="in_order",
            max_tool_calls=2,
            arg_check=lambda calls: any(
                c["name"] == "read_doc_snippet" and c["args"].get("filename") == "webhooks.txt"
                for c in calls
            ),
        ),
        TrajectoryCase(
            label="Case 3: Sequential Dependency + Arg Propagation",
            prompt=(
                "Look up workspace ws_alpha99 to find its monthly limit, then calculate "
                "its overage cost if it sent 2500000 events at $0.002 per extra event."
            ),
            expected_tools=["lookup_workspace_plan", "calculate_overage_cost"],
            mode="exact",
            max_tool_calls=2,
            arg_check=lambda calls: any(
                c["name"] == "calculate_overage_cost"
                and c["args"].get("plan_limit") == 2_000_000
                and c["args"].get("events_used") == 2_500_000
                for c in calls
            ),
        ),
    ]

    all_passed = True
    for case in cases:
        state = app.invoke({"messages": [HumanMessage(content=case.prompt)], "steps": 0})
        actual_calls = extract_tool_calls(state["messages"])
        report = score_trajectory(actual_calls, case)
        all_passed = all_passed and report["passed"]

        print(f"\n=== {case.label} ===")
        print(f"Expected ({case.mode}): {case.expected_tools}")
        print(f"Actual trace: {actual_calls}")
        print(
            f"Exact={report['modes']['exact']} | InOrder={report['modes']['in_order']} | "
            f"Subset={report['modes']['subset']} | WithinBudget={report['within_budget']} | "
            f"ArgsOK={report['args_ok']} -> {'PASS' if report['passed'] else 'FAIL'}"
        )
        print(f"Final Answer: {state['messages'][-1].content}")

    assert all_passed, "One or more trajectory evaluation cases failed!"
    print("\nAll trajectory evaluations PASSED.")


if __name__ == "__main__":
    main()
