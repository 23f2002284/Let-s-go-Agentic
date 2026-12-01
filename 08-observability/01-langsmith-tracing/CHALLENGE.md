# Challenge 5.11: Trace-Driven Latency Audit & Secret Redaction

> Saved for later — complete after finishing the core modules!

## Why This Matters

LangSmith records raw tool inputs and outputs by default — which can accidentally leak API keys, emails, or PII into your tracing dashboard!

## Your Mission

1. Add a `redact_secrets` pre-processor or LangSmith `hide_inputs` / `hide_outputs` filter (`Client(hide_inputs=..., hide_outputs=...)` or custom wrapper) on a tool that receives a simulated secret key (`sk_live_987654321`).
2. Verify in LangSmith that the trace still records timing, token usage, and status while `sk_live_...` appears as `[REDACTED]`!
