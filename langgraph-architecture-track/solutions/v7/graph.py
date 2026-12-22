"""Hardened graph builder for ClaimFlow Desk (v7)."""

from __future__ import annotations

from langgraph.cache.memory import InMemoryCache
from langgraph.graph import END, START, StateGraph
from langgraph.types import CachePolicy, RetryPolicy

from .context import DeskContext
from .nodes import (
    budget_guard,
    decision_router,
    execute_payout,
    policy_table_lookup,
    record_vendor_rejection,
    sanctions_lookup,
    synthesize_memo,
    vendor_memory_check,
)
from .state import ClaimInput, ClaimOutput, ClaimState


def _policy_cache_key(state: ClaimState) -> str:
    return str(state.get("category", "general")).strip().lower()


def build_graph() -> StateGraph:
    """Construct hardened v7 graph with context_schema, RetryPolicy & CachePolicy."""
    workflow = StateGraph(
        ClaimState,
        context_schema=DeskContext,
        input_schema=ClaimInput,
        output_schema=ClaimOutput,
    )
    workflow.add_node(
        "sanctions_lookup",
        sanctions_lookup,
        retry_policy=RetryPolicy(
            max_attempts=3,
            initial_interval=0.01,
            backoff_factor=1.5,
            jitter=False,
            retry_on=(ConnectionError, TimeoutError),
        ),
    )
    workflow.add_node(
        "policy_table_lookup",
        policy_table_lookup,
        cache_policy=CachePolicy(ttl=60, key_func=_policy_cache_key),
    )
    workflow.add_node("vendor_memory_check", vendor_memory_check)
    workflow.add_node("budget_guard", budget_guard)
    workflow.add_node("decision_router", decision_router)
    # Deliberately NO RetryPolicy on non-idempotent payout node!
    workflow.add_node("execute_payout", execute_payout)
    workflow.add_node("record_vendor_rejection", record_vendor_rejection)
    workflow.add_node("synthesize_memo", synthesize_memo)

    workflow.add_edge(START, "sanctions_lookup")
    workflow.add_edge("sanctions_lookup", "policy_table_lookup")
    workflow.add_edge("policy_table_lookup", "vendor_memory_check")
    workflow.add_edge("vendor_memory_check", "budget_guard")
    workflow.add_edge("execute_payout", "synthesize_memo")
    workflow.add_edge("record_vendor_rejection", "synthesize_memo")
    workflow.add_edge("synthesize_memo", END)
    return workflow


def build_app(checkpointer=None, store=None, cache=None):
    """Compile hardened v7 graph (defaulting cache to InMemoryCache so CachePolicy works!)."""
    return build_graph().compile(
        checkpointer=checkpointer,
        store=store,
        cache=InMemoryCache() if cache is None else cache,
    )
