"""Contract tests for Module 02 (v2) — Routing, Bounded Cycles & Command."""

from __future__ import annotations

import os

import pytest
from claimflow.graph import build_app
from claimflow.schemas import MODEL_NAME


def test_model_and_mermaid_include_command_destinations() -> None:
    assert MODEL_NAME == "gemini-3.8-flash"
    mermaid = build_app().get_graph().draw_mermaid()
    assert "fast_track" in mermaid
    assert "escalate_reject" in mermaid
    assert "draft_justification" in mermaid
    assert "ready_for_approval" in mermaid
    # Command[Literal[...]] ensures static diagram sees both dynamic branches!
    assert "critique_justification" in mermaid
    assert "critique_justification -.-> ready_for_approval" in mermaid
    assert "critique_justification -.-> draft_justification" in mermaid


def test_fast_track_branch_is_offline_and_skips_llm() -> None:
    out = build_app().invoke(
        {
            "invoice_id": "INV-301",
            "vendor": "StationeryCo",
            "amount_usd": 250.0,
            "country": "US",
            "justification": "Printer ink cartridges.",
        }
    )
    assert out["status"] == "fast_tracked"
    assert out["revision_count"] == 0
    steps = [e["step"] for e in out["audit_log"]]
    assert "fast_track" in steps
    assert "draft_justification" not in steps


def test_escalate_reject_branch_skips_llm() -> None:
    out = build_app().invoke(
        {
            "invoice_id": "INV-302",
            "vendor": "BadActor LLC",
            "amount_usd": 500.0,
            "country": "US",
            "justification": "Consulting.",
            "flags": ["SANCTIONED"],
        }
    )
    assert out["status"] == "rejected"
    assert out["revision_count"] == 0
    assert any(e["step"] == "escalate_reject" for e in out["audit_log"])


@pytest.mark.live
def test_live_bounded_critique_cycle() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.fail("GEMINI_API_KEY is required for live v2 test.")

    out = build_app().invoke(
        {
            "invoice_id": "INV-303",
            "vendor": "Apex Data Labs",
            "amount_usd": 14_500.0,
            "country": "DE",
            "justification": "Q4 analytics warehouse migration and GDPR compliance audit.",
            "max_revisions": 2,
        },
        config={"recursion_limit": 15},
    )
    assert out["status"] == "ready_for_approval"
    assert 1 <= out["revision_count"] <= 2
    assert len(out["compliance_memo"]) > 40
    assert any(e["step"] == "critique_justification" for e in out["audit_log"])
