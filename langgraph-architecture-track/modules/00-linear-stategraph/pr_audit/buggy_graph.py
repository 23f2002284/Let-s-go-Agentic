"""AI-generated v0 ClaimFlow Desk PR — CONTAINS 3 SUBTLE LANGGRAPH BUGS."""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class ClaimInput(TypedDict):
    raw_text: str


# BUG: Internal raw_text leaked here and required summary field omitted!
class ClaimOutput(TypedDict):
    raw_text: str
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str


class ClaimState(TypedDict):
    raw_text: str
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    summary: str
    draft_notes: str


def parse_claim_stub(state: ClaimState) -> dict:
    # BUG: Returns the entire mutated state dictionary instead of a partial update!
    updated = dict(state)
    updated["invoice_id"] = "INV-100"
    updated["vendor"] = "Acme Corp"
    updated["amount_usd"] = 500.0
    updated["status"] = "parsed"
    return updated


def draft_decision(state: ClaimState) -> dict:
    # BUG: Mutates state in place and returns {} — LangGraph silently ignores mutations!
    state["status"] = "pending_review"
    state["summary"] = f"Claim {state['invoice_id']} for {state['vendor']}"
    state["draft_notes"] = "internal scratch note"
    return {}


def audit_orphan(state: ClaimState) -> dict:
    return {"draft_notes": "never runs"}


def build_app():
    workflow = StateGraph(
        ClaimState,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node("parse_claim", parse_claim_stub)
    workflow.add_node("draft_decision", draft_decision)
    workflow.add_node("audit_orphan", audit_orphan)

    workflow.add_edge(START, "parse_claim")
    workflow.add_edge("parse_claim", "draft_decision")
    workflow.add_edge("draft_decision", END)
    return workflow.compile()
