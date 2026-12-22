"""Node functions for ClaimFlow Desk (v1 — offline deterministic)."""

from __future__ import annotations

from .state import ClaimState


def intake_claim(state: ClaimState) -> dict:
    """Tag high-value claims and record the first immutable audit entry."""
    amount = float(state.get("amount_usd", 0.0))
    flags = ["HIGH_VALUE"] if amount >= 10_000.0 else []
    risk = 0.55 if amount >= 10_000.0 else 0.15
    return {
        "flags": flags,
        "risk_score": risk,
        "audit_log": [
            {
                "step": "intake_claim",
                "amount_usd": amount,
                "note": "Intake validated and tagged.",
            }
        ],
    }


def screen_basic_risk(state: ClaimState) -> dict:
    """Inspect country/justification; lower local score must NEVER reduce prior risk_score."""
    country = (state.get("country") or "US").upper()
    justification = (state.get("justification") or "").strip().lower()
    flags: list[str] = []
    local_risk = 0.10  # Intentionally low baseline to prove max_risk is monotonic!

    if country != "US":
        flags.append("CROSS_BORDER")
        local_risk = max(local_risk, 0.45)
    if "urgent" in justification:
        flags.append("URGENT")
        local_risk = max(local_risk, 0.35)
    if len(justification) < 10:
        flags.append("THIN_JUSTIFICATION")
        local_risk = max(local_risk, 0.65)
    if "urgent" in justification and amount_ge(state, 10_000.0):
        flags.append("HIGH_VALUE")  # Duplicate intentional — reducer must deduplicate!

    return {
        "flags": flags,
        "risk_score": local_risk,
        "audit_log": [
            {
                "step": "screen_basic_risk",
                "local_risk": local_risk,
                "flags_added": sorted(set(flags)),
            }
        ],
    }


def amount_ge(state: ClaimState, threshold: float) -> bool:
    return float(state.get("amount_usd", 0.0)) >= threshold


def draft_decision(state: ClaimState) -> dict:
    """Emit pending summary while appending final ledger record."""
    risk = float(state.get("risk_score", 0.0))
    flags = state.get("flags", [])
    status = "manual_review" if risk >= 0.5 else "pending_review"
    summary = (
        f"Claim {state.get('invoice_id', 'UNKNOWN')} for {state.get('vendor', 'UNKNOWN')} "
        f"(${float(state.get('amount_usd', 0.0)):,.2f}) -> {status} "
        f"(risk={risk:.2f}, flags={flags})."
    )
    return {
        "status": status,
        "draft_notes": f"Ledger count before draft={len(state.get('audit_log', []))}",
        "summary": summary,
        "audit_log": [{"step": "draft_decision", "status": status, "risk_score": risk}],
    }
