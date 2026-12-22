"""AI-generated v2 PR — CONTAINS 3 SUBTLE ROUTING / CYCLE / COMMAND BUGS."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

ROUTER_SIDE_EFFECTS: list[str] = []


class ClaimState(TypedDict, total=False):
    amount_usd: float
    revision_count: int
    max_revisions: int
    status: str
    audit_log: Annotated[list[dict[str, Any]], operator.add]


def policy_router(state: ClaimState) -> str:
    # BUG: Side effect inside a pure routing function!
    ROUTER_SIDE_EFFECTS.append("router_mutated_external_world")
    if float(state.get("amount_usd", 0.0)) <= 100.0:
        # BUG: Typo node name ("fasttrack" instead of "fast_track")!
        return "fasttrack"
    return "draft"


def fast_track(state: ClaimState) -> dict:
    return {"status": "fast_tracked"}


def draft(state: ClaimState) -> dict:
    rev = int(state.get("revision_count", 0)) + 1
    return {"revision_count": rev, "audit_log": [{"step": "draft", "rev": rev}]}


# BUG: Missing Literal[...] destination annotation (blind Mermaid diagram!)
def critic(state: ClaimState) -> Command:
    # Always rejects to simulate stubborn LLM critic.
    # BUG: Never checks revision_count >= max_revisions -> GraphRecursionError!
    return Command(
        goto="draft",
        update={"audit_log": [{"step": "critic", "approved": False}]},
    )


def finish(state: ClaimState) -> dict:
    return {"status": "done"}


def build_app():
    g = StateGraph(ClaimState)
    g.add_node("fast_track", fast_track)
    g.add_node("draft", draft)
    g.add_node("critic", critic)
    g.add_node("finish", finish)

    g.add_conditional_edges(
        START,
        policy_router,
        {"fast_track": "fast_track", "draft": "draft"},
    )
    g.add_edge("draft", "critic")
    g.add_edge("fast_track", END)
    g.add_edge("finish", END)
    return g.compile()
