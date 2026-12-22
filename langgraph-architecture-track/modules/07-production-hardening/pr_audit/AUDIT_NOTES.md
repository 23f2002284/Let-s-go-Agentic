# Audit Notes 07 — Root Causes & How to Spot Them

1. **Blind `RetryPolicy` on non-idempotent `execute_payout`**
   - *Bug:* When the bank accepted the transfer and the *response* dropped (`ConnectionError`, which LangGraph's `default_retry_on` retries automatically — unlike plain `OSError`/`TimeoutError`!), `RetryPolicy` re-invoked `execute_payout`, incrementing `PAYOUT_COUNT` to **`2`** (double payment!).
   - *Fix:* Remove blind `RetryPolicy` from side-effecting nodes and enforce a deterministic `idempotency_key` (`f"{tenant_id}:{invoice_id}"`) check before committing any payout.

2. **Missing `tenant_id` in `BaseStore` namespace**
   - *Bug:* `ns = ("vendors",)` puts every customer into one bucket — `tenant-a`'s private fraud flag leaked directly to `tenant-b`!
   - *Fix:* Always scope store namespaces by tenant: `ns = (runtime.context.tenant_id, "vendors")`.

3. **`CachePolicy` without `compile(cache=InMemoryCache())`**
   - *Bug:* LangGraph does not auto-enable a cache backend — `CachePolicy` silently becomes a no-op unless you pass `cache=InMemoryCache()` (or Redis/SQLite cache in prod) to `compile()`.
   - *Fix:* Pass `cache=InMemoryCache()` in `build_app()` and always test cache hit counts explicitly!
