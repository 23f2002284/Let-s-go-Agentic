"""Contract tests for Module 03 (v3) — Dynamic Send Fan-Out & defer=True Reduce."""

from __future__ import annotations

from claimflow.graph import build_app


def test_domestic_small_claim_fans_out_three_checks() -> None:
    out = build_app().invoke(
        {
            "invoice_id": "INV-401",
            "vendor": "GoodTools Inc",
            "amount_usd": 500.0,
            "country": "US",
        },
        config={"max_concurrency": 3},
    )
    assert len(out["check_results"]) == 3
    assert out["status"] == "cleared_for_approval"
    agg_entries = [e for e in out["audit_log"] if e["step"] == "aggregate_checks"]
    assert len(agg_entries) == 1


def test_cross_border_large_claim_fans_out_five_checks_and_detects_risks() -> None:
    out = build_app().invoke(
        {
            "invoice_id": "INV-DUP-1",
            "vendor": "GoodTools Global",
            "amount_usd": 30_000.0,
            "country": "XX",
        },
        config={"max_concurrency": 5},
    )
    names = {r["check"] for r in out["check_results"]}
    assert names == {"sanctions", "duplicate_invoice", "vendor_tier", "geo_risk", "board_policy"}
    assert out["status"] == "rejected"
    assert "DUPLICATE_INVOICE" in out["flags"]
    assert "HIGH_RISK_GEO" in out["flags"]
    assert "BOARD_NOTICE" in out["flags"]
    assert out["risk_score"] == 0.90


def test_zero_checks_empty_fanout_still_runs_aggregator_once() -> None:
    out = build_app().invoke(
        {
            "invoice_id": "INV-403",
            "vendor": "Internal",
            "amount_usd": 10.0,
            "country": "US",
            "skip_checks": True,
        }
    )
    assert out["check_results"] == []
    assert out["status"] == "cleared_for_approval"
    agg_entries = [e for e in out["audit_log"] if e["step"] == "aggregate_checks"]
    assert len(agg_entries) == 1
