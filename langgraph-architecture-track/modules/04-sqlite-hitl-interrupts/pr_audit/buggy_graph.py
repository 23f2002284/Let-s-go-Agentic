"""AI-generated v4 PR — CONTAINS 3 EXPENSIVE HITL / INTERRUPT REPLAY BUGS."""

from __future__ import annotations

from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

EXTERNAL_AUDIT_WRITES: list[str] = []


class ClaimState(TypedDict, total=False):
    invoice_id: str
    approved: bool
    status: str


def approval_node(state: ClaimState) -> dict:
    # BUG 1: Side effect placed BEFORE interrupt()!
    # On Command(resume=...), LangGraph re-executes this node from line 1 -> runs TWICE!
    EXTERNAL_AUDIT_WRITES.append(f"charged:{state.get('invoice_id')}")

    decision = interrupt({"invoice_id": state.get("invoice_id")})
    approved = bool(decision.get("approved", False))
    return {"approved": approved, "status": "paid" if approved else "rejected"}


def build_app(checkpointer=None):
    g = StateGraph(ClaimState)
    g.add_node("approval_node", approval_node)
    g.add_edge(START, "approval_node")
    g.add_edge("approval_node", END)
    return g.compile(checkpointer=checkpointer or MemorySaver())


def start_and_resume_helper(app, invoice_id: str, approve: bool) -> dict:
    # BUG 2: Hardcoded shared thread_id leaks every claim into the same thread!
    cfg = {"configurable": {"thread_id": "default"}}
    app.invoke({"invoice_id": invoice_id}, config=cfg)
    # BUG 3: Resuming by passing a plain dict instead of Command(resume=...) restarts from START!
    return app.invoke({"approved": approve}, config=cfg)
