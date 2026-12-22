"""Node and fan-out functions for ClaimFlow Desk (v3 — offline deterministic)."""

from __future__ import annotations

from langgraph.types import Send

from .state import CheckWorkerInput, ClaimState

SANCTIONED_VENDORS = {"shadow shell llc", "evil corp"}
DUPLICATE_INVOICES = {"INV-DUP-1"}
HIGH_RISK_COUNTRIES = {"XX", "ZZ"}


def intake_claim(state: ClaimState) -> dict:
    """Normalize intake fields before fanning out compliance checks."""
    return {
        "country": (state.get("country") or "US").upper(),
        "audit_log": [{"step": "intake_claim", "invoice_id": state.get("invoice_id", "")}],
    }


def fan_out_checks(state: ClaimState) -> list[Send] | str:
    """Dynamic conditional edge returning N Send('run_check', ...) worker tasks."""
    if state.get("skip_checks"):
        return "aggregate_checks"

    amount = float(state.get("amount_usd", 0.0))
    country = (state.get("country") or "US").upper()
    checks = ["sanctions", "duplicate_invoice", "vendor_tier"]
    if country != "US":
        checks.append("geo_risk")
    if amount >= 25_000.0:
        checks.append("board_policy")

    return [
        Send(
            "run_check",
            {
                "check_name": name,
                "invoice_id": state.get("invoice_id", ""),
                "vendor": state.get("vendor", ""),
                "amount_usd": amount,
                "country": country,
            },
        )
        for name in checks
    ]


def run_check(worker_input: CheckWorkerInput) -> dict:
    """Execute ONE isolated check. Returns ONLY reducer-backed keys (parallel-safe!)."""
    name = worker_input["check_name"]
    vendor_lc = worker_input["vendor"].strip().lower()
    invoice_id = worker_input["invoice_id"]
    amount = float(worker_input["amount_usd"])
    country = worker_input["country"].upper()

    passed = True
    flags: list[str] = []
    risk = 0.05
    detail = "ok"

    if name == "sanctions" and vendor_lc in SANCTIONED_VENDORS:
        passed, flags, risk, detail = False, ["SANCTIONED"], 1.0, "Vendor matched sanctions list."
    elif name == "duplicate_invoice" and invoice_id in DUPLICATE_INVOICES:
        passed, flags, risk, detail = False, ["DUPLICATE_INVOICE"], 0.90, "Invoice already paid."
    elif name == "vendor_tier" and amount >= 10_000.0:
        flags, risk, detail = ["TIER_REVIEW"], 0.35, "Above auto-tier amount."
    elif name == "geo_risk" and country in HIGH_RISK_COUNTRIES:
        passed, flags, risk, detail = False, ["HIGH_RISK_GEO"], 0.85, f"Restricted country: {country}."
    elif name == "board_policy" and amount >= 25_000.0:
        flags, risk, detail = ["BOARD_NOTICE"], 0.50, "Board CFO threshold triggered."

    return {
        "check_results": [{"check": name, "passed": passed, "detail": detail}],
        "flags": flags,
        "risk_score": risk,
        "audit_log": [{"step": "run_check", "check": name, "passed": passed}],
    }


def aggregate_checks(state: ClaimState) -> dict:
    """Reducer node (defer=True) running ONCE after all Send workers finish."""
    results = state.get("check_results", [])
    flags = set(state.get("flags", []))
    failed = [r["check"] for r in results if not r["passed"]]

    if "SANCTIONED" in flags or "DUPLICATE_INVOICE" in flags:
        status = "rejected"
    elif failed:
        status = "manual_review"
    else:
        status = "cleared_for_approval"

    summary = (
        f"Aggregated {len(results)} check(s) for {state.get('invoice_id')}: "
        f"status={status}, failed={failed}."
    )
    return {
        "status": status,
        "summary": summary,
        "audit_log": [{"step": "aggregate_checks", "checks_count": len(results), "status": status}],
    }
