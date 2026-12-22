"""AI-generated v3 PR — CONTAINS 3 SUBTLE SEND FAN-OUT BUGS."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class CheckWorkerInput(TypedDict):
    check_name: str


class ClaimState(TypedDict, total=False):
    checks: list[str]
    # BUG: Plain LastValue field written concurrently by multiple Send workers -> InvalidUpdateError!
    last_checked_by: str
    results: Annotated[list[dict[str, Any]], operator.add]
    aggregated: bool
    summary: str


def fan_out(state: ClaimState) -> list[Send]:
    checks = state.get("checks", [])
    # BUG: Returning [] when checks is empty silently skips aggregate_checks!
    return [Send("run_check", {"check_name": name}) for name in checks]


def run_check(worker_input: CheckWorkerInput) -> dict:
    return {
        "last_checked_by": worker_input["check_name"],
        "results": [{"check": worker_input["check_name"], "ok": True}],
    }


def aggregate_checks(state: ClaimState) -> dict:
    return {
        "aggregated": True,
        "summary": f"Completed {len(state.get('results', []))} checks.",
    }


def build_app():
    g = StateGraph(ClaimState)
    # BUG: Notice run_check is wired, fan_out forgets "aggregate_checks" destination & defer=True.
    g.add_node("run_check", run_check)
    g.add_node("aggregate_checks", aggregate_checks)
    g.add_conditional_edges(START, fan_out, ["run_check"])
    g.add_edge("run_check", "aggregate_checks")
    g.add_edge("aggregate_checks", END)
    return g.compile()
