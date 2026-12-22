"""Contract tests for Module 00 (v0) — Linear StateGraph & Schemas."""

from __future__ import annotations

import os

import pytest
from claimflow.graph import build_app
from claimflow.schemas import MODEL_NAME


def test_model_is_gemini_3_8_flash() -> None:
    assert MODEL_NAME == "gemini-3.8-flash"


def test_graph_topology_mermaid() -> None:
    app = build_app()
    mermaid = app.get_graph().draw_mermaid()
    assert "parse_claim" in mermaid
    assert "draft_decision" in mermaid
    assert "parse_claim --> draft_decision" in mermaid


@pytest.mark.live
def test_live_claim_extraction_and_output_isolation() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.fail("GEMINI_API_KEY is required for live v0 test.")

    app = build_app()
    raw = (
        "Hi finance team, please pay Acme Cloud Ltd $18,500 USD for invoice INV-9042. "
        "This covers Q4 GPU cluster hosting for the ML platform."
    )
    out = app.invoke({"raw_text": raw})

    # Output schema isolation: internal fields MUST NOT leak
    assert "raw_text" not in out
    assert "draft_notes" not in out
    assert set(out.keys()) == {"invoice_id", "vendor", "amount_usd", "status", "summary"}

    # Semantic extraction checks (tolerant to minor formatting variations)
    assert "INV-9042" in out["invoice_id"].upper()
    assert "acme" in out["vendor"].lower()
    assert abs(float(out["amount_usd"]) - 18_500.0) < 1.0
    assert out["status"] == "pending_review"
    assert "INV-9042" in out["summary"]


@pytest.mark.live
def test_live_second_claim_different_category() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.fail("GEMINI_API_KEY is required for live v0 test.")

    app = build_app()
    raw = (
        "Reimbursement request: invoice TRV-301 from Northwind Airlines for 742.50 USD. "
        "Round-trip flight for customer onboarding summit."
    )
    out = app.invoke({"raw_text": raw})

    assert "TRV-301" in out["invoice_id"].upper()
    assert "northwind" in out["vendor"].lower()
    assert abs(float(out["amount_usd"]) - 742.50) < 1.0
    assert out["status"] == "pending_review"
    assert "raw_text" not in out
