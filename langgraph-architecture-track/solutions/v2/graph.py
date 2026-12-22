"""Graph builder for ClaimFlow Desk (v2)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import (
    critique_justification,
    draft_justification,
    escalate_reject,
    fast_track,
    intake_claim,
    ready_for_approval,
    route_after_policy,
)
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph() -> StateGraph:
    """Construct uncompiled v2 StateGraph with routing, bounded loop, and Command."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("intake_claim", intake_claim)
    workflow.add_node("fast_track", fast_track)
    workflow.add_node("escalate_reject", escalate_reject)
    workflow.add_node("draft_justification", draft_justification)
    workflow.add_node("critique_justification", critique_justification)
    workflow.add_node("ready_for_approval", ready_for_approval)

    workflow.add_edge(START, "intake_claim")
    workflow.add_conditional_edges(
        "intake_claim",
        route_after_policy,
        {
            "fast_track": "fast_track",
            "draft_justification": "draft_justification",
            "escalate_reject": "escalate_reject",
        },
    )
    workflow.add_edge("draft_justification", "critique_justification")
    workflow.add_edge("fast_track", END)
    workflow.add_edge("escalate_reject", END)
    workflow.add_edge("ready_for_approval", END)
    return workflow


def build_app():
    """Compile and return the runnable v2 graph."""
    return build_graph().compile()
