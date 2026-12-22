"""Graph builder for ClaimFlow Desk (v3)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import aggregate_checks, fan_out_checks, intake_claim, run_check
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph() -> StateGraph:
    """Construct uncompiled v3 StateGraph with dynamic Send fan-out + defer=True reduce."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("intake_claim", intake_claim)
    workflow.add_node("run_check", run_check)
    workflow.add_node("aggregate_checks", aggregate_checks, defer=True)

    workflow.add_edge(START, "intake_claim")
    workflow.add_conditional_edges(
        "intake_claim",
        fan_out_checks,
        ["run_check", "aggregate_checks"],
    )
    workflow.add_edge("run_check", "aggregate_checks")
    workflow.add_edge("aggregate_checks", END)
    return workflow


def build_app():
    """Compile and return the runnable v3 graph."""
    return build_graph().compile()
