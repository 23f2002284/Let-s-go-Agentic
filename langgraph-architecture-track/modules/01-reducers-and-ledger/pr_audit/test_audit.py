"""Regression tests catching all 3 bugs in Module 01 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v1", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_audit_log_accumulates_instead_of_overwriting() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"invoice_id": "INV-1"})
    assert [e["step"] for e in out["audit_log"]] == ["step_one", "step_two"]


def test_merge_flags_is_pure_deduped_sorted_and_none_safe() -> None:
    mod = _load_buggy()
    left = ["B", "A"]
    merged = mod.merge_flags(left, ["A", "C"])
    assert merged == ["A", "B", "C"]
    assert left == ["B", "A"]  # Must NOT mutate left!
    assert mod.merge_flags(None, ["X"]) == ["X"]


def test_risk_score_stays_bounded_monotonic_max() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"invoice_id": "INV-1"})
    assert out["risk_score"] == 0.65
