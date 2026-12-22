"""Regression tests catching all 3 bugs in Module 06 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v6", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_subgraph_escalates_via_command_parent() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"fail": True})
    assert out["status"] == "escalated"


def test_subgraph_does_not_double_append_parent_audit_log() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"fail": False})
    parent_entries = [e for e in out["audit_log"] if e["step"] == "parent.start"]
    assert len(parent_entries) == 1


def test_subgraph_inherits_parent_checkpointer() -> None:
    mod = _load_buggy()
    sub = mod.build_subgraph()
    assert sub.checkpointer is None
