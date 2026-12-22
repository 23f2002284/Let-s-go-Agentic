"""Graph builder for ClaimFlow Desk (v1)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import draft_decision, intake_claim, screen_basic_risk
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph() -> StateGraph:
    """Construct uncompiled v1 StateGraph with reducer-backed audit ledger."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("intake_claim", intake_claim)
    workflow.add_node("screen_basic_risk", screen_basic_risk)
    workflow.add_node("draft_decision", draft_decision)

    workflow.add_edge(START, "intake_claim")
    workflow.add_edge("intake_claim", "screen_basic_risk")
    workflow.add_edge("screen_basic_risk", "draft_decision")
    workflow.add_edge("draft_decision", END)
    return workflow


def build_app():
    """Compile and return the runnable v1 graph."""
    return build_graph().compile()
