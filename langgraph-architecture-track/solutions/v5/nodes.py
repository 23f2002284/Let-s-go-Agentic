"""Nodes for ClaimFlow Desk (v5 — supports forensic checkpoint replay)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from langgraph.types import Command

from .schemas import RISK_REJECT_THRESHOLD
from .state import ClaimState


def make_score_claim(scorer: Callable[[ClaimState], float] | None = None):
    """Upstream scoring node whose invocation count proves forks skip re-execution."""

    def score_claim(state: ClaimState) -> dict:
        score = float(scorer(state)) if scorer is not None else 0.92
        flags = ["HIGH_RISK_SCORE"] if score >= RISK_REJECT_THRESHOLD else []
        return {
            "risk_score": score,
            "flags": flags,
            "audit_log": [{"step": "score_claim", "risk_score": score}],
        }

    return score_claim


def decide_claim(state: ClaimState) -> Command[Literal["execute_payout", "reject_claim"]]:
    """Decision node downstream of score_claim."""
    score = float(state.get("risk_score", 0.0))
    if score >= RISK_REJECT_THRESHOLD:
        return Command(
            goto="reject_claim",
            update={"audit_log": [{"step": "decide_claim", "decision": "reject", "score": score}]},
        )
    return Command(
        goto="execute_payout",
        update={"audit_log": [{"step": "decide_claim", "decision": "approve", "score": score}]},
    )


def execute_payout(state: ClaimState) -> dict:
    ref = f"PAY-{state.get('invoice_id', 'UNKNOWN')}"
    return {
        "status": "paid",
        "payout_ref": ref,
        "audit_log": [{"step": "execute_payout", "payout_ref": ref}],
    }


def reject_claim(state: ClaimState) -> dict:
    return {
        "status": "rejected",
        "payout_ref": "REJECTED",
        "audit_log": [{"step": "reject_claim"}],
    }
