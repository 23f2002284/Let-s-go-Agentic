# Challenge 24-03 · Compile & Reflectively Evolve a Multi-Stage SLA Router (`dspy` + `GEPA`)

> **Domain:** Enterprise Support & Engineering Ops · **Builds on:** [main.py](main.py)

## Why This Matters

Hand-tuned prompts break silently whenever new escalation rules appear or when you swap foundation models (`gemini-2.5-flash` ↔ `gemini-3.1-pro-preview`). Compiling declarative `dspy` modules lets your test suite automatically re-optimize prompts after every policy update.

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched):

1. **Build a Two-Stage `dspy.Module` Pipeline:**
   - Stage 1 (`ExtractPolicySignals`): extracts `(is_security, impacted_customers_count, billing_amount_usd)`.
   - Stage 2 (`SelectSLATier`): maps signals + raw ticket into (`P0_IMMEDIATE`, `P1_4H`, `P2_24H`, `P3_SELF_SERVE`).
2. **Write a Per-Predictor `GEPAFeedbackMetric`:**
   - Accept `pred_name` so `GEPA` receives targeted feedback identifying whether Stage 1 signal extraction or Stage 2 policy mapping caused the wrong SLA tier.
3. **Compile, Compare & Budget-Gate:**
   - Compare uncompiled accuracy vs `dspy.BootstrapFewShot` vs `dspy.GEPA` (`max_metric_calls=20`) on a 12-example train/dev split, plot/print the Pareto frontier via `pareto_frontier_select`, and add 3 `DummyLM` `pytest` checks proving compilation improves dev score cleanly.
