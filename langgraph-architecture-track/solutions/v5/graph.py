"""Graph builder for ClaimFlow Desk (v5)."""

from __future__ import annotations

from collections.abc import Callable

from langgraph.graph import END, START, StateGraph

from .nodes import decide_claim, execute_payout, make_score_claim, reject_claim
from .state import ClaimInput, ClaimOutput, ClaimState


def build_graph(scorer: Callable[[ClaimState], float] | None = None) -> StateGraph:
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("score_claim", make_score_claim(scorer))
    workflow.add_node("decide_claim", decide_claim)
    workflow.add_node("execute_payout", execute_payout)
    workflow.add_node("reject_claim", reject_claim)

    workflow.add_edge(START, "score_claim")
    workflow.add_edge("score_claim", "decide_claim")
    workflow.add_edge("execute_payout", END)
    workflow.add_edge("reject_claim", END)
    return workflow


def build_app(checkpointer=None, scorer: Callable[[ClaimState], float] | None = None):
    return build_graph(scorer=scorer).compile(checkpointer=checkpointer)
