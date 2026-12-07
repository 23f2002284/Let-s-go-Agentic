# Lesson 15-02 · Resilience & PII Guardrails (`ToolRetry`, `ModelFallback`, `CallLimits`, `PIIMiddleware`)

> **Domain:** FinTech / Healthcare Intake · **Concepts:** `PIIMiddleware`, `ToolRetryMiddleware`, `ModelFallbackMiddleware`, `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`

Demonstrates LangChain v1+'s production batteries-included middleware stack. Instead of writing custom retry loops, regex scrubbers, model fallback try/except blocks, and iteration counters, you declare composable middleware layers around `create_agent(...)` to protect PII, survive transient tool/model outages, and cap runaway costs.

## Files

- `main.py` — Runs three FinTech/Healthcare Intake scenarios:
  1. **PII Scrubbing + Flaky Tool Retry:** Redacts emails & SSNs (`redact`) and masks credit cards (`mask`) before Gemini ever sees the prompt or tool results, while `ToolRetryMiddleware` recovers from 2 transient `503` failures in `verify_insurance_eligibility`.
  2. **Primary Model Outage Failover:** `ModelFallbackMiddleware` catches a failing primary model (`primary-pro`) and fails over seamlessly to `gemini-2.5-flash`.
  3. **Runaway Call Caps:** `ToolCallLimitMiddleware` + `ModelCallLimitMiddleware` enforce hard per-run ceilings cleanly.
- `CHALLENGE.md` — Unsolved follow-up chaos test verifying zero raw PII leaks to the model across inputs and tool outputs.

## How to Run

```bash
python 15-langchain-v1-harness/02-resilience-and-pii-middleware/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Scrub sensitive PII across both user prompts and tool outputs before LLM calls, automatically retry flaky tools with backoff, fail over on primary model errors, and enforce hard model/tool call budgets.
2. **What Can Go Wrong:**
   - **Scrubbing only user input (`apply_to_tool_results=False`):** Even if user input is clean, CRM/EHR tools often return raw emails, cards, or SSNs inside `ToolMessage` payloads — leaking PII on the very next model turn.
   - **Zero-delay tight retries:** Retrying without `initial_delay` + `backoff_factor` hammers downstream APIs during outages.
   - **`exit_behavior="error"` vs `"continue"` / `"end"`:** Raising hard exceptions on call limits crashes user requests instead of returning a graceful partial summary.
3. **Success Criteria:**
   - Scenario 1's `@wrap_model_call` audit confirms zero raw email, SSN, or credit-card digits reach Gemini, while `verify_insurance_eligibility` succeeds on attempt 3 after 2 transparent retries.
   - Scenario 2 recovers cleanly from primary model failure via `ModelFallbackMiddleware`.
   - Scenario 3 hits `ToolCallLimitMiddleware(run_limit=1)` on repeated tool calls and terminates cleanly.

## What We Learned (Observed From Live Run)

- **Built-in `credit_card` detector enforces Luhn validation:** In our first run, `4111-1111-1111-4242` passed through unmasked because it fails Luhn checksum; switching to Luhn-valid `4111-1111-1111-1111` masked it cleanly to `****-****-****-1111` alongside `[REDACTED_EMAIL]` and `[REDACTED_SSN]` across both `HumanMessage` and `ToolMessage`.
- **Transparent retries save LLM turns:** `verify_insurance_eligibility` failed on attempts `#1` and `#2` and succeeded on `#3` inside `ToolRetryMiddleware` without burning extra LLM calls.
- **Seamless failover & loop caps:** `ModelFallbackMiddleware` transparently recovered from `FailingPrimaryChatModel`, and `ToolCallLimitMiddleware(run_limit=1)` returned `"Tool call limit exceeded..."` on the second call.
- Chaos-test & zero-leak spy audit saved in [CHALLENGE.md](CHALLENGE.md).
