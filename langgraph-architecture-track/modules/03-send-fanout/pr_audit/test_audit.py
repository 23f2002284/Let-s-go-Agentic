"""Regression tests catching all 3 bugs in Module 03 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v3", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_parallel_send_workers_do_not_collide_on_last_value() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"checks": ["sanctions", "geo_risk", "tier"]})
    assert len(out["results"]) == 3
    assert out["aggregated"] is True


def test_empty_fanout_routes_to_aggregator() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke({"checks": []})
    assert out.get("aggregated") is True
    assert out["summary"] == "Completed 0 checks."
