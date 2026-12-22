"""AI-generated v7 PR — CONTAINS 3 DANGEROUS PRODUCTION HARDENING BUGS."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore
from langgraph.types import CachePolicy, RetryPolicy

PAYOUT_COUNT = 0
POLICY_CALLS = 0
_ATTEMPT = 0


@dataclass
class Ctx:
    tenant_id: str


class ClaimState(TypedDict, total=False):
    invoice_id: str
    vendor: str
    category: str
    mark_fraud: bool
    vendor_hits: int
    status: str


def policy_lookup(state: ClaimState) -> dict:
    global POLICY_CALLS
    POLICY_CALLS += 1
    return {"status": "policy_loaded"}


def vendor_memory(state: ClaimState, runtime: Runtime[Ctx]) -> dict:
    # BUG 2: Shared namespace omits runtime.context.tenant_id -> CROSS-TENANT LEAK!
    ns = ("vendors",)
    key = state.get("vendor", "").lower()
    if state.get("mark_fraud"):
        runtime.store.put(ns, key, {"hits": 1})
    item = runtime.store.get(ns, key)
    return {"vendor_hits": int(item.value["hits"]) if item else 0}


def execute_payout(state: ClaimState) -> dict:
    # BUG 1: Blind RetryPolicy on a NON-IDEMPOTENT payout node -> DOUBLE PAYMENT!
    global PAYOUT_COUNT, _ATTEMPT
    _ATTEMPT += 1
    PAYOUT_COUNT += 1
    if _ATTEMPT == 1:
        raise ConnectionError("Network blip AFTER bank accepted transfer!")
    return {"status": "paid"}


def build_app(store=None):
    g = StateGraph(ClaimState, context_schema=Ctx)
    g.add_node(
        "policy_lookup",
        policy_lookup,
        cache_policy=CachePolicy(ttl=60, key_func=lambda s: str(s.get("category", "gen"))),
    )
    g.add_node("vendor_memory", vendor_memory)
    g.add_node(
        "execute_payout",
        execute_payout,
        retry_policy=RetryPolicy(max_attempts=2, initial_interval=0.01, jitter=False),
    )
    g.add_edge(START, "policy_lookup")
    g.add_edge("policy_lookup", "vendor_memory")
    g.add_edge("vendor_memory", "execute_payout")
    g.add_edge("execute_payout", END)
    # BUG 3: Forgot cache=InMemoryCache() -> CachePolicy silently does nothing!
    return g.compile(store=store or InMemoryStore())
