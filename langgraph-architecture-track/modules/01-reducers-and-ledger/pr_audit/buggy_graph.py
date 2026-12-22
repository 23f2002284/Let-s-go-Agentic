"""AI-generated v1 ClaimFlow Desk PR — CONTAINS 3 SUBTLE REDUCER BUGS."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph


# BUG: Mutates `left` in place AND crashes if `left` is None!
def merge_flags(left: list[str], right: list[str]) -> list[str]:
    left.extend(right)
    return left


class ClaimState(TypedDict, total=False):
    invoice_id: str
    # BUG: Missing Annotated[..., operator.add] — second node clobbers audit_log!
    audit_log: list[dict[str, Any]]
    # Uses buggy mutating reducer (also leaves duplicates unsorted!)
    flags: Annotated[list[str], merge_flags]
    risk_score: Annotated[float, operator.add]  # BUG: Wait — check if summing > 1.0 makes sense!


def step_one(state: ClaimState) -> dict:
    return {
        "audit_log": [{"step": "step_one"}],
        "flags": ["HIGH_VALUE", "URGENT"],
        "risk_score": 0.60,
    }


def step_two(state: ClaimState) -> dict:
    return {
        "audit_log": [{"step": "step_two"}],
        "flags": ["HIGH_VALUE", "CROSS_BORDER"],
        "risk_score": 0.65,
    }


def build_app():
    g = StateGraph(ClaimState)
    g.add_node("step_one", step_one)
    g.add_node("step_two", step_two)
    g.add_edge(START, "step_one")
    g.add_edge("step_one", "step_two")
    g.add_edge("step_two", END)
    return g.compile()
