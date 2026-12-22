"""Regression tests catching all 3 bugs in Module 00 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v0", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_in_place_mutation_must_be_returned() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"raw_text": "Pay Acme $500 for INV-100"})
    assert out["status"] == "pending_review"


def test_output_schema_hides_raw_text_and_exposes_summary() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"raw_text": "Pay Acme $500 for INV-100"})
    assert "raw_text" not in out
    assert "summary" in out and "INV-100" in out["summary"]


def test_parse_claim_returns_partial_delta_only() -> None:
    mod = _load_buggy()
    delta = mod.parse_claim_stub({"raw_text": "secret incoming email"})
    assert "raw_text" not in delta


def test_no_unreachable_orphan_node() -> None:
    mod = _load_buggy()
    mermaid = mod.build_app().get_graph().draw_mermaid()
    assert "audit_orphan" not in mermaid
