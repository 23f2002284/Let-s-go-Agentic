"""Node and routing functions for ClaimFlow Desk (v2)."""

from __future__ import annotations

from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command

from .schemas import MODEL_NAME, MemoCritique, extract_text
from .state import ClaimState


def intake_claim(state: ClaimState) -> dict:
    """Normalize intake fields and tag basic risk indicators."""
    amount = float(state.get("amount_usd", 0.0))
    country = (state.get("country") or "US").upper()
    flags: list[str] = []
    risk = 0.15
    if amount >= 10_000.0:
        flags.append("HIGH_VALUE")
        risk = max(risk, 0.55)
    if country != "US":
        flags.append("CROSS_BORDER")
        risk = max(risk, 0.45)
    return {
        "country": country,
        "revision_count": int(state.get("revision_count", 0)),
        "max_revisions": int(state.get("max_revisions", 2)),
        "flags": flags,
        "risk_score": risk,
        "audit_log": [{"step": "intake_claim", "amount_usd": amount, "country": country}],
    }


def route_after_policy(
    state: ClaimState,
) -> Literal["fast_track", "draft_justification", "escalate_reject"]:
    """Pure routing function — NO side effects, NO LLM calls."""
    flags = set(state.get("flags", []))
    risk = float(state.get("risk_score", 0.0))
    amount = float(state.get("amount_usd", 0.0))

    if "SANCTIONED" in flags or risk >= 0.9:
        return "escalate_reject"
    if amount <= 1_000.0 and risk < 0.5:
        return "fast_track"
    return "draft_justification"


def fast_track(state: ClaimState) -> dict:
    """Auto-approve low-risk claims without calling the LLM."""
    memo = (
        f"Auto-approved under policy: {state.get('invoice_id')} "
        f"(${float(state.get('amount_usd', 0.0)):,.2f}) for {state.get('vendor')}."
    )
    return {
        "status": "fast_tracked",
        "compliance_memo": memo,
        "summary": memo,
        "audit_log": [{"step": "fast_track"}],
    }


def escalate_reject(state: ClaimState) -> dict:
    """Immediately reject sanctioned or extreme-risk claims."""
    memo = (
        f"Rejected by policy gate: {state.get('invoice_id')} "
        f"(risk={float(state.get('risk_score', 0.0)):.2f}, flags={state.get('flags', [])})."
    )
    return {
        "status": "rejected",
        "compliance_memo": memo,
        "summary": memo,
        "audit_log": [{"step": "escalate_reject"}],
    }


def draft_justification(state: ClaimState) -> dict:
    """Writer node: draft or revise a compliance memo via live gemini-3.8-flash."""
    rev = int(state.get("revision_count", 0)) + 1
    feedback = state.get("critic_feedback", "")
    llm = ChatGoogleGenerativeAI(model=MODEL_NAME)

    prompt = (
        f"Write a concise (3-5 sentence) financial compliance justification memo.\n"
        f"Invoice ID: {state.get('invoice_id')}\n"
        f"Vendor: {state.get('vendor')}\n"
        f"Amount USD: ${float(state.get('amount_usd', 0.0)):,.2f}\n"
        f"Country: {state.get('country', 'US')}\n"
        f"Raw Justification: {state.get('justification', '')}\n"
        f"Risk Flags: {state.get('flags', [])}\n"
    )
    if feedback:
        prompt += f"\nAddress this reviewer feedback strictly:\n{feedback}\n"

    response = llm.invoke(
        [
            SystemMessage(content="You are a concise FinOps compliance analyst."),
            HumanMessage(content=prompt),
        ]
    )
    memo = extract_text(response)
    return {
        "compliance_memo": memo,
        "revision_count": rev,
        "audit_log": [{"step": "draft_justification", "revision": rev}],
    }


def critique_justification(
    state: ClaimState,
) -> Command[Literal["draft_justification", "ready_for_approval"]]:
    """Critic node using Command(goto=..., update=...) with explicit Literal destinations."""
    rev = int(state.get("revision_count", 0))
    max_rev = int(state.get("max_revisions", 2))

    llm = ChatGoogleGenerativeAI(model=MODEL_NAME).with_structured_output(MemoCritique)
    critique: MemoCritique = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a strict compliance auditor. Approve ONLY if the memo explicitly names "
                    "the invoice ID, vendor, USD amount, and business rationale. Keep feedback concise."
                )
            ),
            HumanMessage(content=state.get("compliance_memo", "")),
        ]
    )

    if critique.approved or rev >= max_rev:
        reason = "critic_approved" if critique.approved else "max_revisions_reached"
        return Command(
            goto="ready_for_approval",
            update={
                "critic_feedback": critique.feedback,
                "audit_log": [
                    {
                        "step": "critique_justification",
                        "decision": "ready_for_approval",
                        "reason": reason,
                        "revision": rev,
                    }
                ],
            },
        )

    return Command(
        goto="draft_justification",
        update={
            "critic_feedback": critique.feedback,
            "audit_log": [
                {
                    "step": "critique_justification",
                    "decision": "revise",
                    "feedback": critique.feedback,
                    "revision": rev,
                }
            ],
        },
    )


def ready_for_approval(state: ClaimState) -> dict:
    """Finalize memo package ready for human sign-off."""
    summary = (
        f"Claim {state.get('invoice_id')} ready for approval after "
        f"{state.get('revision_count', 0)} memo revision(s)."
    )
    return {
        "status": "ready_for_approval",
        "summary": summary,
        "audit_log": [{"step": "ready_for_approval"}],
    }
