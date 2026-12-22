"""Hardened production nodes for ClaimFlow Desk (v7)."""

from __future__ import annotations

from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.runtime import Runtime
from langgraph.types import Command

from .context import DeskContext
from .schemas import MODEL_NAME, extract_text
from .state import ClaimState


def _vendor_key(vendor: str) -> str:
    return vendor.strip().lower().replace(" ", "_")


def sanctions_lookup(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Idempotent external lookup — safe target for RetryPolicy!"""
    vendor = state.get("vendor", "")
    res = runtime.context.sanctions_client(vendor)
    flagged = bool(res.get("flagged", False))
    return {
        "flags": ["SANCTIONED"] if flagged else [],
        "risk_score": 0.95 if flagged else 0.10,
        "audit_log": [{"step": "sanctions_lookup", "flagged": flagged}],
    }


def policy_table_lookup(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Deterministic lookup — ideal target for CachePolicy + compile(cache=InMemoryCache())."""
    category = state.get("category", "general")
    rule = runtime.context.policy_lookup(category)
    return {
        "policy_rule": rule,
        "audit_log": [{"step": "policy_table_lookup", "category": category}],
    }


def vendor_memory_check(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Read cross-thread vendor risk history strictly scoped by (tenant_id, 'vendors')."""
    if runtime.store is None:
        return {"vendor_history_hits": 0, "audit_log": [{"step": "vendor_memory_check", "store": False}]}

    namespace = (runtime.context.tenant_id, "vendors")
    item = runtime.store.get(namespace, _vendor_key(state.get("vendor", "")))
    if item is None:
        return {"vendor_history_hits": 0, "audit_log": [{"step": "vendor_memory_check", "hit": False}]}

    hits = int(item.value.get("fraud_incidents", 0))
    flags = ["REPEAT_OFFENDER"] if hits > 0 else []
    risk = 0.90 if hits > 0 else 0.10
    return {
        "vendor_history_hits": hits,
        "flags": flags,
        "risk_score": risk,
        "audit_log": [{"step": "vendor_memory_check", "hit": True, "fraud_incidents": hits}],
    }


def budget_guard(
    state: ClaimState,
) -> Command[Literal["budget_guard", "decision_router", "synthesize_memo"]]:
    """Check RemainingSteps BEFORE hitting GraphRecursionError and degrade gracefully."""
    target_loops = int(state.get("force_budget_loops", 0))
    done = int(state.get("loop_count", 0))
    remaining = int(state.get("remaining_steps", 99))

    if target_loops > done:
        if remaining <= 4:
            return Command(
                goto="synthesize_memo",
                update={
                    "status": "budget_exhausted_partial",
                    "budget_truncated": True,
                    "audit_log": [{"step": "budget_guard", "remaining": remaining, "truncated": True}],
                },
            )
        return Command(
            goto="budget_guard",
            update={
                "loop_count": done + 1,
                "audit_log": [{"step": "budget_guard", "loop": done + 1, "remaining": remaining}],
            },
        )

    return Command(
        goto="decision_router",
        update={"budget_truncated": False, "audit_log": [{"step": "budget_guard", "passed": True}]},
    )


def decision_router(
    state: ClaimState,
    runtime: Runtime[DeskContext],
) -> Command[Literal["execute_payout", "record_vendor_rejection"]]:
    """Route based on risk flags and tenant-specific limits from Runtime context."""
    flags = set(state.get("flags", []))
    risk = float(state.get("risk_score", 0.0))
    if "SANCTIONED" in flags or "REPEAT_OFFENDER" in flags or risk >= 0.85 or state.get("mark_vendor_fraud"):
        return Command(
            goto="record_vendor_rejection",
            update={"audit_log": [{"step": "decision_router", "route": "reject"}]},
        )
    return Command(
        goto="execute_payout",
        update={"audit_log": [{"step": "decision_router", "route": "payout"}]},
    )


def execute_payout(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Side-effect node — NO blind RetryPolicy; protected by deterministic idempotency_key!"""
    idem_key = f"{runtime.context.tenant_id}:{state.get('invoice_id', 'UNKNOWN')}"
    receipt = runtime.context.ledger_client.pay(
        idempotency_key=idem_key,
        vendor=state.get("vendor", ""),
        amount_usd=float(state.get("amount_usd", 0.0)),
    )
    return {
        "status": "paid",
        "payout_ref": receipt["payout_ref"],
        "audit_log": [
            {
                "step": "execute_payout",
                "idempotency_key": idem_key,
                "replayed": receipt["replayed"],
            }
        ],
    }


def record_vendor_rejection(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Reject claim and persist vendor fraud count into tenant-isolated BaseStore."""
    if runtime.store is not None and state.get("mark_vendor_fraud"):
        namespace = (runtime.context.tenant_id, "vendors")
        key = _vendor_key(state.get("vendor", ""))
        existing = runtime.store.get(namespace, key)
        prev = int(existing.value.get("fraud_incidents", 0)) if existing else 0
        runtime.store.put(
            namespace,
            key,
            {"vendor": state.get("vendor", ""), "fraud_incidents": prev + 1},
        )
    return {
        "status": "rejected",
        "payout_ref": "REJECTED",
        "audit_log": [{"step": "record_vendor_rejection", "tenant_id": runtime.context.tenant_id}],
    }


def synthesize_memo(state: ClaimState, runtime: Runtime[DeskContext]) -> dict:
    """Final executive memo — uses live gemini-3.8-flash when runtime.context.use_live_llm is True."""
    if not runtime.context.use_live_llm:
        if runtime.context.memo_fn is not None:
            memo = runtime.context.memo_fn(dict(state))
        else:
            memo = (
                f"[{runtime.context.tenant_id}] Invoice {state.get('invoice_id')} "
                f"({state.get('vendor')}, ${float(state.get('amount_usd', 0.0)):,.2f}) -> "
                f"status={state.get('status')}, ref={state.get('payout_ref', 'N/A')}."
            )
        return {"executive_memo": memo, "audit_log": [{"step": "synthesize_memo", "mode": "stub"}]}

    llm = ChatGoogleGenerativeAI(model=MODEL_NAME)
    response = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a CFO executive assistant. Write a concise 2-3 sentence executive "
                    "claim decision memo naming the invoice ID, vendor, USD amount, final status, "
                    "and any risk flags or payout reference."
                )
            ),
            HumanMessage(
                content=(
                    f"Tenant: {runtime.context.tenant_id}\n"
                    f"Invoice: {state.get('invoice_id')}\n"
                    f"Vendor: {state.get('vendor')}\n"
                    f"Amount USD: ${float(state.get('amount_usd', 0.0)):,.2f}\n"
                    f"Status: {state.get('status')}\n"
                    f"Payout Ref: {state.get('payout_ref', 'N/A')}\n"
                    f"Flags: {state.get('flags', [])}\n"
                    f"Risk Score: {float(state.get('risk_score', 0.0)):.2f}\n"
                    f"Budget Truncated: {bool(state.get('budget_truncated', False))}\n"
                )
            ),
        ]
    )
    memo = extract_text(response)
    return {"executive_memo": memo, "audit_log": [{"step": "synthesize_memo", "mode": "live"}]}
