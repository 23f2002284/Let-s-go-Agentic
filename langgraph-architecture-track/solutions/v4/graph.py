"""Graph builder for ClaimFlow Desk (v4)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from langgraph.graph import END, START, StateGraph

from .nodes import intake_claim, make_approval_gate, make_execute_payout, reject_claim
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph(
    side_effect_recorder: Callable[[dict[str, Any]], None] | None = None,
) -> StateGraph:
    """Construct uncompiled v4 graph with tiered/dual durable HITL approvals."""
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("intake_claim", intake_claim)
    workflow.add_node("approval_gate", make_approval_gate())
    workflow.add_node("execute_payout", make_execute_payout(side_effect_recorder))
    workflow.add_node("reject_claim", reject_claim)

    workflow.add_edge(START, "intake_claim")
    workflow.add_edge("intake_claim", "approval_gate")
    workflow.add_edge("execute_payout", END)
    workflow.add_edge("reject_claim", END)
    return workflow


def build_app(
    checkpointer=None,
    side_effect_recorder: Callable[[dict[str, Any]], None] | None = None,
):
    """Compile v4 graph with an explicit checkpointer (e.g. SqliteSaver)."""
    return build_graph(side_effect_recorder=side_effect_recorder).compile(
        checkpointer=checkpointer
    )
