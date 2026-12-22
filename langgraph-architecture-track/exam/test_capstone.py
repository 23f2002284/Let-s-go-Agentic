"""Capstone regression suite catching all 6 production bugs in exam/buggy_capstone.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command


def _load_capstone():
    path = Path(__file__).resolve().parent / "buggy_capstone.py"
    spec = importlib.util.spec_from_file_location("buggy_capstone", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_bug1_parallel_checks_accumulate_audit_log_without_last_value_race() -> None:
    mod = _load_capstone()
    mod.SIDE_EFFECTS.clear()
    app = mod.build_app()
    cfg = {"configurable": {"thread_id": "cap-1"}}
    ctx = mod.OnboardingContext("tenant-a")
    app.invoke({"vendor_id": "v1", "checks": ["domain", "breach"]}, config=cfg, context=ctx)
    out = app.invoke(Command(resume={"approved": True}), config=cfg, context=ctx)
    assert len(out["check_results"]) == 2
    assert len(out["audit_log"]) >= 2


def test_bug2_empty_fanout_still_progresses_to_approval() -> None:
    mod = _load_capstone()
    mod.SIDE_EFFECTS.clear()
    app = mod.build_app()
    cfg = {"configurable": {"thread_id": "cap-2"}}
    ctx = mod.OnboardingContext("tenant-a")
    paused = app.invoke({"vendor_id": "v2", "checks": []}, config=cfg, context=ctx)
    assert "__interrupt__" in paused


def test_bug3_side_effect_runs_once_across_interrupt_resume() -> None:
    mod = _load_capstone()
    mod.SIDE_EFFECTS.clear()
    app = mod.build_app()
    cfg = {"configurable": {"thread_id": "cap-3"}}
    ctx = mod.OnboardingContext("tenant-a")
    app.invoke({"vendor_id": "v3", "checks": ["domain"]}, config=cfg, context=ctx)
    app.invoke(Command(resume={"approved": True}), config=cfg, context=ctx)
    assert len(mod.SIDE_EFFECTS) == 1


def test_bug4_rejected_status_mutation_persisted_and_tenant_isolated() -> None:
    mod = _load_capstone()
    mod.SIDE_EFFECTS.clear()
    store = InMemoryStore()
    app = mod.build_app(store=store)

    cfg_a = {"configurable": {"thread_id": "cap-4a"}}
    app.invoke({"vendor_id": "v-bad", "checks": ["domain"]}, config=cfg_a, context=mod.OnboardingContext("t-a"))
    out_a = app.invoke(Command(resume={"approved": False}), config=cfg_a, context=mod.OnboardingContext("t-a"))
    assert out_a["status"] == "rejected_final"

    cfg_b = {"configurable": {"thread_id": "cap-4b"}}
    out_b_paused = app.invoke(
        {"vendor_id": "v-bad", "checks": ["domain"]},
        config=cfg_b,
        context=mod.OnboardingContext("t-b"),
    )
    assert out_b_paused.get("vendor_flagged") is False


def test_bug5_and_6_subgraph_inherits_checkpointer_escalates_and_does_not_blind_retry() -> None:
    mod = _load_capstone()
    mod.PROVISION_ATTEMPTS = 0
    sub = mod.build_provision_subgraph()
    assert sub.checkpointer is None

    app = mod.build_app(checkpointer=MemorySaver(), store=InMemoryStore())
    cfg = {"configurable": {"thread_id": "cap-5"}}
    ctx = mod.OnboardingContext("t-a")
    app.invoke({"vendor_id": "v5", "checks": ["domain"], "fail_provision": True}, config=cfg, context=ctx)
    out = app.invoke(Command(resume={"approved": True}), config=cfg, context=ctx)
    assert out["status"] == "manual_it_ops"
    assert mod.PROVISION_ATTEMPTS == 1
