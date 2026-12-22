"""Regression tests catching all 3 bugs in Module 07 pr_audit/buggy_graph.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from langgraph.store.memory import InMemoryStore


def _load_buggy():
    path = Path(__file__).resolve().parent / "buggy_graph.py"
    spec = importlib.util.spec_from_file_location("buggy_v7", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_payout_never_double_charges_on_retry() -> None:
    mod = _load_buggy()
    mod.PAYOUT_COUNT = 0
    mod._ATTEMPT = 0
    app = mod.build_app()
    # Even if timeout triggers retry, idempotency_key guard MUST keep PAYOUT_COUNT == 1!
    try:
        app.invoke({"invoice_id": "INV-1", "vendor": "V1", "category": "cloud"}, context=mod.Ctx("t1"))
    except ConnectionError:
        pass
    assert mod.PAYOUT_COUNT == 1


def test_cache_policy_actually_caches() -> None:
    mod = _load_buggy()
    mod.POLICY_CALLS = 0
    mod.PAYOUT_COUNT = 0
    mod._ATTEMPT = 5  # Skip first-attempt timeout for cache check
    app = mod.build_app()
    app.invoke({"invoice_id": "INV-2", "vendor": "V2", "category": "cloud"}, context=mod.Ctx("t1"))
    app.invoke({"invoice_id": "INV-3", "vendor": "V3", "category": "cloud"}, context=mod.Ctx("t1"))
    assert mod.POLICY_CALLS == 1


def test_base_store_isolates_tenants() -> None:
    mod = _load_buggy()
    mod._ATTEMPT = 5
    store = InMemoryStore()
    app = mod.build_app(store=store)
    app.invoke(
        {"invoice_id": "INV-4", "vendor": "BadV", "category": "cloud", "mark_fraud": True},
        context=mod.Ctx("tenant-a"),
    )
    out_b = app.invoke(
        {"invoice_id": "INV-5", "vendor": "BadV", "category": "cloud", "mark_fraud": False},
        context=mod.Ctx("tenant-b"),
    )
    assert out_b["vendor_hits"] == 0
