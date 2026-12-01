# Challenge 5.8: Per-Tool Timeouts & Partial-Result Retry

> Saved for later — complete after finishing the core modules!

## Why This Matters

In production, one hung downstream API shouldn't stall `asyncio.gather` for 30 seconds while your other tools already finished in 0.6s.

## Your Mission

1. Wrap each tool invocation in `07-async/01-async-tool-calls/main.py` with `asyncio.wait_for(..., timeout=1.0)`.
2. Add a slow tool (`fetch_audit_log`) that sleeps `2.5s` so it reliably triggers `asyncio.TimeoutError`.
3. Verify the fast tools return normally while the slow tool cleanly reports `"ToolError: timed out after 1.0s"` without delaying the whole batch!
