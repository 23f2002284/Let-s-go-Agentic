"""Parent nodes for ClaimFlow Desk (v6)."""

from __future__ import annotations

from .state import ClaimState


def intake_claim(state: ClaimState) -> dict:
    return {
        "status": "in_settlement",
        "audit_log": [{"step": "parent.intake_claim", "invoice_id": state.get("invoice_id", "")}],
    }


def finalize_claim(state: ClaimState) -> dict:
    return {
        "status": "paid",
        "audit_log": [{"step": "parent.finalize_claim", "payout_ref": state.get("payout_ref", "")}],
    }


def manual_reconciliation(state: ClaimState) -> dict:
    return {
        "status": "manual_reconciliation",
        "flags": ["SETTLEMENT_ROLLED_BACK"],
        "audit_log": [
            {
                "step": "parent.manual_reconciliation",
                "compensations_executed": state.get("compensations_executed", []),
            }
        ],
    }
