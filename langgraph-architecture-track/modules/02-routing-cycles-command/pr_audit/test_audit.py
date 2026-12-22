"""Regression tests catching all 3 bugs in Module 02 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v2", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_critic_cycle_terminates_at_max_revisions() -> None:
    mod = _load_buggy()
    out = mod.build_app().invoke(
        {"amount_usd": 500.0, "revision_count": 0, "max_revisions": 2},
        config={"recursion_limit": 12},
    )
    assert out["status"] == "done"
    assert out["revision_count"] <= 2


def test_router_is_pure_and_returns_valid_node() -> None:
    mod = _load_buggy()
    mod.ROUTER_SIDE_EFFECTS.clear()
    out = mod.build_app().invoke({"amount_usd": 50.0})
    assert out["status"] == "fast_tracked"
    assert mod.ROUTER_SIDE_EFFECTS == []


def test_command_node_exposes_destinations_in_mermaid() -> None:
    mod = _load_buggy()
    mermaid = mod.build_app().get_graph().draw_mermaid()
    assert "critic -.-> draft" in mermaid
    assert "critic -.-> finish" in mermaid
