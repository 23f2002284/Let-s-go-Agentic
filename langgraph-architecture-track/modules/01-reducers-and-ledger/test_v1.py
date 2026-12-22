"""Contract tests for Module 01 (v1) — Custom Reducers & Immutable Audit Ledger."""

from __future__ import annotations

from claimflow.graph import build_app
from claimflow.state import max_risk, merge_unique_sorted


def test_merge_unique_sorted_is_pure_and_none_safe() -> None:
    left = ["URGENT", "HIGH_VALUE"]
    right = ["CROSS_BORDER", "HIGH_VALUE"]
    merged = merge_unique_sorted(left, right)
    assert merged == ["CROSS_BORDER", "HIGH_VALUE", "URGENT"]
    assert left == ["URGENT", "HIGH_VALUE"]  # Must NOT mutate caller input!
    assert merge_unique_sorted(None, ["A"]) == ["A"]
    assert merge_unique_sorted(["B"], None) == ["B"]


def test_max_risk_is_monotonic_none_safe_and_clamped() -> None:
    assert max_risk(0.55, 0.10) == 0.55
    assert max_risk(None, 0.35) == 0.35
    assert max_risk(0.8, 1.4) == 1.0
    assert max_risk(-0.2, 0.0) == 0.0


def test_ledger_accumulates_and_risk_never_drops() -> None:
    app = build_app()
    out = app.invoke(
        {
            "invoice_id": "INV-201",
            "vendor": "CloudNine",
            "amount_usd": 15_000.0,
            "country": "US",
            "justification": "Urgent annual GPU cluster reservation renewal.",
        }
    )
    steps = [entry["step"] for entry in out["audit_log"]]
    assert steps == ["intake_claim", "screen_basic_risk", "draft_decision"]
    # Duplicate HIGH_VALUE must be deduplicated and sorted!
    assert out["flags"] == ["HIGH_VALUE", "URGENT"]
    # screen_basic_risk produced local_risk=0.35, must NOT lower intake risk=0.55!
    assert out["risk_score"] == 0.55
    assert out["status"] == "manual_review"


def test_omitted_optional_initial_fields_safe() -> None:
    app = build_app()
    out = app.invoke(
        {
            "invoice_id": "INV-202",
            "vendor": "PaperCo",
            "amount_usd": 200.0,
            "country": "US",
            "justification": "Monthly office printer paper supply order.",
        }
    )
    assert out["flags"] == []
    assert out["risk_score"] == 0.15
    assert out["status"] == "pending_review"
    assert len(out["audit_log"]) == 3
