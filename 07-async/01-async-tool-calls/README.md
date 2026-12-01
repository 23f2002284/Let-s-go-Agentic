# Phase 5.3.1 · Parallel Async Tool Calls (`01-async-tool-calls`)

Executes multiple `async def` `@tool` calls concurrently using `asyncio.gather` + `asyncio.Semaphore`, benchmarks sequential vs. parallel latency, and isolates single-tool failures inside an async LangGraph `tools_node`.

## How to Run

```bash
python 07-async/01-async-tool-calls/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Define 3 async diagnostic tools (`fetch_billing_status`, `fetch_webhook_health`, `fetch_rate_limit_usage`), measure sequential vs. parallel `asyncio.gather` speedup, and run them concurrently inside an async LangGraph `tools_node` with failure isolation.
2. **What Can Go Wrong:**
   - **Event-loop blocking:** Calling sync `time.sleep` or blocking HTTP inside `async def` silently degrades parallel calls back to sequential.
   - **Cascading failure:** Calling `asyncio.gather` without error isolation crashes sibling tool calls when 1 of 3 fails.
   - **Unbounded burst:** Running too many concurrent tool calls without `asyncio.Semaphore` triggers API `429` rate limits.
3. **Success Criteria:**
   - Pure tool benchmark demonstrates ~2.5–3x speedup (`~1.8s` sequential vs `~0.6s` parallel).
   - Healthy workspace runs all 3 tool calls in one parallel round (`~0.6s` tool phase).
   - Broken-webhook workspace isolates the `504` error and still reports billing and rate limits.

## What We Learned (Observed From Live Run)

- **Near-ideal concurrency:** `Sequential: 1.823s` vs `Parallel (asyncio.gather): 0.609s` → **2.99x speedup** across 3 × `0.6s` I/O tools.
- **Live LangGraph parallel tool execution:** Inside `tools_node`, all 3 tool calls emitted by `gemini-2.5-flash` ran together in `0.613s` (healthy) and `0.612s` (partial failure).
- **Failure isolation worked:** When `fetch_webhook_health` raised a `504` timeout on `ws_broken_webhook`, sibling billing and rate-limit results still arrived cleanly and the agent summarized both the healthy metrics and the failed check.
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

