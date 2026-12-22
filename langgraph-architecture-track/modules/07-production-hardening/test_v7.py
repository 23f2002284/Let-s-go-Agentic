"""Contract tests for Module 07 (v7) — Production Hardening & Live Executive Memo."""

from __future__ import annotations

import os

import pytest
from claimflow.context import DeskContext, IdempotentLedger
from claimflow.graph import build_app
from claimflow.schemas import MODEL_NAME
from langgraph.cache.memory import InMemoryCache
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore


def test_retry_policy_recovers_transient_lookup_and_cache_deduplicates() -> None:
    sanctions_calls = 0
    policy_calls = 0

    def flaky_sanctions(_vendor: str) -> dict:
        nonlocal sanctions_calls
        sanctions_calls += 1
        if sanctions_calls < 3:
            raise ConnectionError("Temporary sanctions timeout")
        return {"flagged": False}

    def slow_policy(category: str) -> dict:
        nonlocal policy_calls
        policy_calls += 1
        return {"category": category, "max_auto": 1_000.0}

    ledger = IdempotentLedger()
    ctx = DeskContext(
        tenant_id="tenant-a",
        sanctions_client=flaky_sanctions,
        policy_lookup=slow_policy,
        ledger_client=ledger,
        use_live_llm=False,
    )
    app = build_app(checkpointer=MemorySaver(), store=InMemoryStore(), cache=InMemoryCache())

    out1 = app.invoke(
        {"invoice_id": "INV-801", "vendor": "GoodCloud", "amount_usd": 500.0, "category": "cloud"},
        config={"configurable": {"thread_id": "t-801"}},
        context=ctx,
    )
    out2 = app.invoke(
        {"invoice_id": "INV-801", "vendor": "GoodCloud", "amount_usd": 500.0, "category": "cloud"},
        config={"configurable": {"thread_id": "t-802"}},
        context=ctx,
    )

    assert out1["status"] == "paid"
    assert sanctions_calls >= 3  # Recovered on 3rd attempt via RetryPolicy
    assert policy_calls == 1     # Deduplicated across runs via CachePolicy!
    # Idempotency key guarantees identical invoice pays strictly ONCE!
    assert ledger.payout_count == 1
    assert out1["payout_ref"] == out2["payout_ref"]


def test_base_store_persists_across_threads_and_isolates_tenants() -> None:
    store = InMemoryStore()
    app = build_app(store=store, cache=InMemoryCache())

    ctx_a = DeskContext(tenant_id="tenant-a", use_live_llm=False)
    ctx_b = DeskContext(tenant_id="tenant-b", use_live_llm=False)

    # Tenant A marks vendor as fraud on thread 1
    r1 = app.invoke(
        {
            "invoice_id": "INV-810",
            "vendor": "Shady Consulting",
            "amount_usd": 2_000.0,
            "category": "consulting",
            "mark_vendor_fraud": True,
        },
        config={"configurable": {"thread_id": "ta-1"}},
        context=ctx_a,
    )
    assert r1["status"] == "rejected"

    # Tenant A sees repeat offender on brand-new thread 2!
    r2 = app.invoke(
        {
            "invoice_id": "INV-811",
            "vendor": "Shady Consulting",
            "amount_usd": 500.0,
            "category": "consulting",
        },
        config={"configurable": {"thread_id": "ta-2"}},
        context=ctx_a,
    )
    assert r2["status"] == "rejected"
    assert "REPEAT_OFFENDER" in r2["flags"]
    assert r2["vendor_history_hits"] == 1

    # Tenant B MUST NOT see Tenant A's vendor fraud record!
    r3 = app.invoke(
        {
            "invoice_id": "INV-812",
            "vendor": "Shady Consulting",
            "amount_usd": 500.0,
            "category": "consulting",
        },
        config={"configurable": {"thread_id": "tb-1"}},
        context=ctx_b,
    )
    assert r3["status"] == "paid"
    assert r3["vendor_history_hits"] == 0
    assert "REPEAT_OFFENDER" not in r3["flags"]


def test_remaining_steps_triggers_graceful_partial_wrapup() -> None:
    app = build_app(store=InMemoryStore(), cache=InMemoryCache())
    ctx = DeskContext(tenant_id="tenant-a", use_live_llm=False)
    out = app.invoke(
        {
            "invoice_id": "INV-820",
            "vendor": "LoopVendor",
            "amount_usd": 100.0,
            "category": "misc",
            "force_budget_loops": 50,
        },
        config={"recursion_limit": 12},
        context=ctx,
    )
    assert out["status"] == "budget_exhausted_partial"
    assert out["budget_truncated"] is True
    assert out["executive_memo"]


@pytest.mark.live
def test_live_executive_memo_synthesis() -> None:
    assert MODEL_NAME == "gemini-3.8-flash"
    if not os.environ.get("GEMINI_API_KEY"):
        pytest.fail("GEMINI_API_KEY is required for live v7 test.")

    app = build_app(store=InMemoryStore(), cache=InMemoryCache())
    ctx = DeskContext(tenant_id="acme-prod", use_live_llm=True)
    out = app.invoke(
        {
            "invoice_id": "INV-899",
            "vendor": "Helios Compute",
            "amount_usd": 7_450.0,
            "category": "cloud",
        },
        config={"configurable": {"thread_id": "live-899"}},
        context=ctx,
    )
    memo = out["executive_memo"]
    assert out["status"] == "paid"
    assert "INV-899" in memo
    assert "helios" in memo.lower()
    assert len(memo) > 30
