"""Regression tests catching all 3 bugs in Module 04 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v4", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_side_effect_runs_once_and_resume_uses_command() -> None:
    mod = _load_buggy()
    mod.EXTERNAL_AUDIT_WRITES.clear()
    app = mod.build_app()
    out = mod.start_and_resume_helper(app, "INV-900", approve=True)
    assert out.get("status") == "paid"
    assert len(mod.EXTERNAL_AUDIT_WRITES) == 1


def test_distinct_claims_use_distinct_thread_ids() -> None:
    mod = _load_buggy()
    mod.EXTERNAL_AUDIT_WRITES.clear()
    app = mod.build_app()
    out1 = mod.start_and_resume_helper(app, "INV-A", approve=True)
    out2 = mod.start_and_resume_helper(app, "INV-B", approve=False)
    assert out1.get("status") == "paid"
    assert out2.get("status") == "rejected"
    assert mod.EXTERNAL_AUDIT_WRITES == ["charged:INV-A", "charged:INV-B"]
