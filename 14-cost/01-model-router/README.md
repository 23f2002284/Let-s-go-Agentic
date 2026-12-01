# Phase 6.4.1 · Complexity-Based Model Router (`01-model-router`)

Routes simple lookups to `gemini-2.5-flash` and complex architectural/security reasoning to `gemini-3.1-pro-preview` via a lightweight Flash complexity classifier, tracking routed USD spend against an all-Pro baseline.

## How to Run

```bash
python 14-cost/01-model-router/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Classify prompt complexity (`SIMPLE` vs `COMPLEX`), route execution to the matching Gemini tier, and measure actual cost vs. running every query on `gemini-3.1-pro-preview`.
2. **What Can Go Wrong:**
   - **Expensive router:** Using `gemini-3.1-pro-preview` to decide whether to use `gemini-2.5-flash` defeats the cost savings — always keep the router tiny/fast.
   - **Under-routing hard queries:** Sending security/architecture reasoning to Flash can hurt answer quality; calibrate routing criteria with evals.
3. **Success Criteria:**
   - Simple queries route to `gemini-2.5-flash`, complex architecture queries route to `gemini-3.1-pro-preview`, and total cost beats the all-Pro baseline.

## What We Learned (Observed From Live Run)

- Note: `gemini-2.5-pro` is deprecated for new keys; switching the Pro tier to `gemini-3.1-pro-preview` resolved the 404 cleanly.
- The 2 `SIMPLE` queries routed to `gemini-2.5-flash` at `$0.000076` and `$0.000063` (~**94% cheaper** than Pro's `$0.001235` / `$0.001020`), while the 2 `COMPLEX` queries escalated to `gemini-3.1-pro-preview`.
- Orchestrator-Worker 10-run benchmark challenge saved in [CHALLENGE.md](CHALLENGE.md).

