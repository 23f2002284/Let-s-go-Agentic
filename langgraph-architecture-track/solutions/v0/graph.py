"""Graph builder for ClaimFlow Desk (v0)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import draft_decision, parse_claim
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph() -> StateGraph:
    """Construct uncompiled v0 StateGraph with explicit input/output schemas."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("parse_claim", parse_claim)
    workflow.add_node("draft_decision", draft_decision)

    workflow.add_edge(START, "parse_claim")
    workflow.add_edge("parse_claim", "draft_decision")
    workflow.add_edge("draft_decision", END)
    return workflow


def build_app():
    """Compile and return the runnable v0 graph."""
    return build_graph().compile()
