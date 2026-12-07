# Challenge 15-02 · Chaos-Test Flaky Tools & Prove Zero Raw PII Leaks to Model

> **Domain:** FinTech / Healthcare Intake · **Builds on:** [main.py](main.py)

## Why This Matters

Security & reliability guarantees shouldn't rely on eyeballing console output. Production teams run automated chaos tests with a **spy model / interceptor** asserting that *zero* raw secrets or PII ever appear in the messages handed to the LLM, even when tools fail, retry, or return dirty payloads.

## Your Mission

1. **PII Leak Audit Harness (`pytest`):**
   - Build a test fixture with `@wrap_model_call` that records every `ModelRequest.messages` payload sent to the LLM across a multi-turn intake flow.
   - Feed synthetic PII in **both** the user prompt AND `lookup_patient_intake` tool output (email, credit card, SSN, plus a custom `"MRN-\\d{6}"` Medical Record Number detector).
   - Assert **zero** raw PII strings appear anywhere in the recorded model-bound payloads (`apply_to_input=True`, `apply_to_tool_results=True`, `apply_to_output=True`).
2. **Chaos Fault-Injection Test:**
   - Configure a tool that fails `2` times with `TimeoutError` (within `max_retries=2` -> succeeds) and another that fails `4` times permanently (exhausts retries -> `on_failure="continue"` hands graceful error to LLM).
   - Assert exact retry attempt counts and verify `ModelCallLimitMiddleware(run_limit=3)` prevents infinite retry-reask loops when a tool stays permanently down.
