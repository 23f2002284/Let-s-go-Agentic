# Lesson 16-05 · `RemainingSteps` & Graceful Wrap-Up Before `recursion_limit`

> **Domain:** Competitive Market Mapper · **Concepts:** `langgraph.managed.RemainingSteps`, Budget-Aware Loop Guards, Graceful Partial-Progress Synthesis vs `GraphRecursionError`

Demonstrates how to keep iterative LangGraph agents from crashing with `GraphRecursionError` under tight step budgets. By adding `remaining_steps: RemainingSteps` to state, nodes read the exact countdown to `recursion_limit` and pivot cleanly to a synthesis node (`synthesize_brief`) while there are still enough steps left to summarize partial findings.

## Files

- `main.py` — Runs the exact same compiled Competitive Market Mapper graph over 5 payment competitors under two step budgets (`recursion_limit=6` -> graceful early wrap-up after partial research; `recursion_limit=14` -> full 5/5 coverage).
- `CHALLENGE.md` — Unsolved follow-up challenge for partial-progress synthesis with priority ordering and explicit `coverage_gaps` reporting.

## How to Run

```bash
python 16-langgraph-advanced/05-remaining-steps-and-guards/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Research a queue of competitors one by one, monitor `state["remaining_steps"]` on every iteration, and transition cleanly to `synthesize_brief` whenever `remaining_steps <= 2` so `GraphRecursionError` never fires.
2. **What Can Go Wrong:**
   - **Checking `remaining_steps <= 0` or `<= 1`:** By the time `remaining_steps == 1`, routing to a synthesis node and then `END` can already exceed `recursion_limit`! Always reserve at least `2` steps (or `N` steps matching the longest wrap-up chain) before entering synthesis.
   - **Silent truncation without disclosing gaps:** Returning a partial summary as if it covered 100% of competitors misleads users—always pass `pending_competitors` into synthesis so the output states exact coverage.
   - **Treating `RemainingSteps` as a normal input field:** LangGraph manages `RemainingSteps` automatically; don't overwrite it in node return dicts.
3. **Success Criteria:**
   - Run 1 (`recursion_limit=6`) completes with exit code `0` (no `GraphRecursionError`), `status="wrapped_up_early"`, and discloses unresearched competitors.
   - Run 2 (`recursion_limit=14`) completes all 5 competitors (`status="complete"`).

## What We Learned (Observed From Live Run)

- **Exact `RemainingSteps` countdown:** Under `recursion_limit=6`, `remaining_steps` ticked `5 -> 4 -> 3 -> 2`; checking `rem <= 2` left enough budget for `synthesize_brief` + `END` without raising `GraphRecursionError`, returning `4/5` profiles with `skipped=['Braintree']`.
- **Same graph scales cleanly:** Increasing only `config={"recursion_limit": 14}` finished all `5/5` competitors (`status="complete"`, `skipped=[]`) with zero code changes.
- Priority-ranked & checkpoint-resumable partial-progress challenge saved in [CHALLENGE.md](CHALLENGE.md).
