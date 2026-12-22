"""Nodes for ClaimFlow Desk (v4 — durable HITL with zero side effects before interrupt())."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal

from langgraph.types import Command, interrupt

from .schemas import AUTO_APPROVE_LIMIT, DUAL_APPROVAL_LIMIT
from .state import ClaimState


def intake_claim(state: ClaimState) -> dict:
    amount = float(state.get("amount_usd", 0.0))
    flags = ["HIGH_VALUE"] if amount > DUAL_APPROVAL_LIMIT else []
    risk = 0.55 if amount > DUAL_APPROVAL_LIMIT else 0.20
    return {
        "flags": flags,
        "risk_score": risk,
        "status": "awaiting_approval",
        "audit_log": [{"step": "intake_claim", "invoice_id": state.get("invoice_id", "")}],
    }


def make_approval_gate():
    """Create approval node with ZERO side effects before any interrupt() call."""

    def approval_gate(
        state: ClaimState,
    ) -> Command[Literal["execute_payout", "reject_claim"]]:
        amount = float(state.get("amount_usd", 0.0))
        invoice_id = state.get("invoice_id", "")
        vendor = state.get("vendor", "")

        if amount <= AUTO_APPROVE_LIMIT:
            return Command(
                goto="execute_payout",
                update={
                    "approvals": [{"role": "policy_auto", "approved": True, "approver": "system"}],
                    "audit_log": [{"step": "approval_gate", "decision": "auto_approved"}],
                },
            )

        # Tier 1 interrupt — on resume this function re-runs from line 1, so NO side effects above!
        first_decision: dict[str, Any] = interrupt(
            {
                "stage": "manager_or_finance_vp",
                "role": "finance_vp" if amount > DUAL_APPROVAL_LIMIT else "manager",
                "invoice_id": invoice_id,
                "vendor": vendor,
                "amount_usd": amount,
            }
        )
        first_role = "finance_vp" if amount > DUAL_APPROVAL_LIMIT else "manager"
        approvals = [
            {
                "role": first_role,
                "approved": bool(first_decision.get("approved", False)),
                "approver": first_decision.get("approver", "unknown"),
                "note": first_decision.get("note", ""),
            }
        ]
        if not first_decision.get("approved", False):
            return Command(
                goto="reject_claim",
                update={
                    "approvals": approvals,
                    "rejection_reason": first_decision.get("note", f"Rejected by {first_role}"),
                    "audit_log": [{"step": "approval_gate", "decision": "rejected", "by": first_role}],
                },
            )

        if amount > DUAL_APPROVAL_LIMIT:
            second_decision: dict[str, Any] = interrupt(
                {
                    "stage": "compliance_signoff",
                    "role": "compliance_officer",
                    "invoice_id": invoice_id,
                    "vendor": vendor,
                    "amount_usd": amount,
                }
            )
            approvals.append(
                {
                    "role": "compliance_officer",
                    "approved": bool(second_decision.get("approved", False)),
                    "approver": second_decision.get("approver", "unknown"),
                    "note": second_decision.get("note", ""),
                }
            )
            if not second_decision.get("approved", False):
                return Command(
                    goto="reject_claim",
                    update={
                        "approvals": approvals,
                        "rejection_reason": second_decision.get("note", "Rejected by compliance_officer"),
                        "audit_log": [
                            {
                                "step": "approval_gate",
                                "decision": "rejected",
                                "by": "compliance_officer",
                            }
                        ],
                    },
                )

        return Command(
            goto="execute_payout",
            update={
                "approvals": approvals,
                "audit_log": [{"step": "approval_gate", "decision": "approved"}],
            },
        )

    return approval_gate


def make_execute_payout(side_effect_recorder: Callable[[dict[str, Any]], None] | None = None):
    """Side effects live strictly in a downstream node AFTER all interrupts clear."""

    def execute_payout(state: ClaimState) -> dict:
        ref = f"PAY-{state.get('invoice_id', 'UNKNOWN')}"
        if side_effect_recorder is not None:
            side_effect_recorder(
                {
                    "invoice_id": state.get("invoice_id", ""),
                    "vendor": state.get("vendor", ""),
                    "amount_usd": float(state.get("amount_usd", 0.0)),
                    "payout_ref": ref,
                }
            )
        return {
            "status": "paid",
            "payout_ref": ref,
            "audit_log": [{"step": "execute_payout", "payout_ref": ref}],
        }

    return execute_payout


def reject_claim(state: ClaimState) -> dict:
    return {
        "status": "rejected",
        "payout_ref": "REJECTED",
        "audit_log": [{"step": "reject_claim", "reason": state.get("rejection_reason", "")}],
    }
