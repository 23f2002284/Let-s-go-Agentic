# Phase 5.2.3 · Trajectory Evaluation (`03-trajectory-eval`)

Evaluates the **full reasoning and tool-calling chain** of a LangGraph agent — not just its final string — using **Exact**, **In-Order**, and **Subset** trajectory matchers, step budgets, and argument-propagation checks.

## How to Run

```bash
python 06-evaluation/03-trajectory-eval/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Run a live tool-using agent on known test prompts, extract the ordered `tool_calls` trace (`name` + `args`), and verify expected tool sequences (`exact`, `in_order`, `subset`), step budgets, and argument propagation across dependent steps.
2. **What Can Go Wrong:**
   - **Brittle exact checks:** Failing valid runs when independent tools run in different orders (`subset` vs `exact`).
   - **Hallucinated tool args:** Agent calls `calculate_overage_cost` with guessed limits instead of propagating `plan_limit` from `lookup_workspace_plan`.
   - **Hidden inefficiency:** Agent reaches the right answer while wasting extra steps.
3. **Success Criteria:**
   - All 3 live cases pass: 0-tool direct knowledge, 1-tool doc snippet lookup, and 2-step sequential dependency (`lookup_workspace_plan` → `calculate_overage_cost` with `plan_limit=2_000_000`).

## What We Learned (Observed From Live Run)

- **Argument propagation matters as much as tool order:** In Case 3, the agent cleanly looked up `ws_alpha99` first (`plan=Pro`, `2000000`) and propagated `plan_limit=2000000` into `calculate_overage_cost` without guessing.
- **Matching modes serve different test needs:** `exact` works well for strict sequential dependencies (`lookup -> calculate`), whereas `in_order` or `subset` avoids false failures when extra helper reads or parallel calls are valid.
- Saved Challenge 5.6 (5-case trajectory suite for Quest 2) in [CHALLENGE.md](CHALLENGE.md).

