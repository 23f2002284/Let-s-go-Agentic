"""Regression tests catching all 3 bugs in Module 05 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v5", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_rewind_and_fix_forks_before_decide_without_rerunning_upstream() -> None:
    mod = _load_buggy()
    mod.UPSTREAM_CALLS.clear()
    app = mod.build_app()
    cfg = {"configurable": {"thread_id": "t-fork"}}

    first = app.invoke({}, config=cfg)
    assert first["status"] == "bad"
    assert len(mod.UPSTREAM_CALLS) == 1

    fixed = mod.rewind_and_fix(app, "t-fork", new_val=10)
    assert fixed["status"] == "ok"
    assert fixed["val"] == 10
    assert len(mod.UPSTREAM_CALLS) == 1  # Must NOT re-run upstream!
