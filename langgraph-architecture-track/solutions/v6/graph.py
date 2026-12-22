"""Parent graph builder for ClaimFlow Desk (v6)."""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import finalize_claim, intake_claim, manual_reconciliation
from .settlement import build_settlement_subgraph
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph() -> StateGraph:
    """Wire nested settlement subgraph directly as a node (enables Command.PARENT + subgraphs=True)."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    settlement_sub = build_settlement_subgraph()

    workflow.add_node("intake_claim", intake_claim)
    workflow.add_node(
        "settlement",
        settlement_sub,
        destinations=("finalize_claim", "manual_reconciliation"),
    )
    workflow.add_node("finalize_claim", finalize_claim)
    workflow.add_node("manual_reconciliation", manual_reconciliation)

    workflow.add_edge(START, "intake_claim")
    workflow.add_edge("intake_claim", "settlement")
    # No unconditional edge out of `settlement`! Both emit_receipt and escalate_parent
    # route explicitly via Command(graph=Command.PARENT) so only ONE branch fires.
    workflow.add_edge("finalize_claim", END)
    workflow.add_edge("manual_reconciliation", END)
    return workflow


def build_app(checkpointer=None):
    return build_graph().compile(checkpointer=checkpointer)
