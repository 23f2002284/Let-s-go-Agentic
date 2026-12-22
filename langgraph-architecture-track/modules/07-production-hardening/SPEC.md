# Module 07 (`v7`) — Production Hardening (`Runtime`, `BaseStore`, Policies & Live Memo)

> **LLM Mode:** Hybrid — offline deterministic resilience/isolation/policy tests + **Live `gemini-3.8-flash`** (`@pytest.mark.live`) executive claim memo synthesis!

## Why This Upgrade Matters

This final refactor separates **prototype graphs** from **production systems**:
- **`context_schema=DeskContext` + `Runtime[DeskContext]`:** Keeps live clients, secrets, and tenant limits *outside* checkpointed `ClaimState` (serializable, fresh per request, zero stale policies).
- **`BaseStore` (`InMemoryStore`) namespaced by `(tenant_id, "vendors")`:** Remembers repeat fraudsters across *different* `thread_id`s while strictly preventing Tenant A from seeing Tenant B's history.
- **`RetryPolicy` ONLY on idempotent external lookups (`sanctions_lookup`)** — **never** blind-retry a non-idempotent payout node! Protect `execute_payout` with a deterministic **`idempotency_key`**.
- **`CachePolicy(ttl=60)` + `compile(cache=InMemoryCache())`:** Avoids repeating deterministic policy-table lookups (note: without `compile(cache=...)`, `CachePolicy` silently does nothing!).
- **`RemainingSteps` managed value:** Exits gracefully to `synthesize_memo` before `GraphRecursionError` crashes the request.
- **Live `gemini-3.8-flash` executive memo synthesis** summarizing the hardened run cleanly.

## Target Topology

```mermaid
flowchart LR
    CTX(["DeskContext\n(Runtime DI)"]):::store
    STORE[("BaseStore\n(tenant_id, 'vendors')")]:::store
    CACHE[("InMemoryCache\n(TTL 60s)")]:::store

    START((START)) --> sanctions_lookup["sanctions_lookup\n(RetryPolicy x3)"]
    sanctions_lookup --> policy_table_lookup["policy_table_lookup\n(CachePolicy 60s)"]
    policy_table_lookup --> vendor_memory_check["vendor_memory_check\n(tenant BaseStore)"]
    vendor_memory_check --> budget_guard{"budget_guard\n(RemainingSteps)"}
    budget_guard -. "loop while > 4 steps" .-> budget_guard
    budget_guard -. "low steps" .-> synthesize_memo
    budget_guard -- "ready" --> decision_router{"decision_router"}
    decision_router --> execute_payout["execute_payout\n(idempotency_key, NO RetryPolicy)"]
    decision_router --> record_vendor_rejection["record_vendor_rejection\n(updates tenant Store)"]
    execute_payout --> synthesize_memo["synthesize_memo\n(live gemini-3.8-flash)"]
    record_vendor_rejection --> synthesize_memo
    synthesize_memo --> END((END))

    CTX -. "DI" .-> sanctions_lookup
    CTX -. "DI" .-> execute_payout
    CACHE <-. "cache" .-> policy_table_lookup
    STORE <-. "isolated" .-> vendor_memory_check
    record_vendor_rejection -. "put" .-> STORE

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class sanctions_lookup,policy_table_lookup,vendor_memory_check,execute_payout added
    class budget_guard,decision_router guard
    class record_vendor_rejection danger
    class synthesize_memo llm
```

## Refactor Requirements (`app/`)

- Create `app/context.py` with `IdempotentLedger` and `@dataclass class DeskContext` (`tenant_id`, `auto_approve_limit`, `manager_limit`, `sanctions_client`, `policy_lookup`, `ledger_client`, `use_live_llm=True`, `memo_fn=None`).
- Add `remaining_steps: RemainingSteps` to `ClaimState` (and keep **zero** clients/secrets in `ClaimState`).
- Implement `sanctions_lookup` (`RetryPolicy`), `policy_table_lookup` (`CachePolicy` + `compile(cache=InMemoryCache())`), `vendor_memory_check` / `record_vendor_rejection` (`(runtime.context.tenant_id, "vendors")`), `budget_guard` (`RemainingSteps`), `decision_router`, `execute_payout` (`idempotency_key`, no blind `RetryPolicy`), and `synthesize_memo` (live `gemini-3.8-flash` when `use_live_llm=True`).

## Verification Commands

```powershell
# Fast offline production-invariant checks:
pytest "langgraph-architecture-track/modules/07-production-hardening/test_v7.py" -m "not live" -v

# Full suite including live gemini-3.8-flash executive memo synthesis:
pytest "langgraph-architecture-track/modules/07-production-hardening/test_v7.py" -v

# PR Audit:
pytest "langgraph-architecture-track/modules/07-production-hardening/pr_audit/test_audit.py" -v
```
