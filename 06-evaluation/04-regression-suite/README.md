# Phase 5.2.4 · Regression Suite (`04-regression-suite`)

Runs a frozen **Golden Dataset** across prompt versions (`v1_naive` vs `v2_strict`), grades every response with our calibrated `JudgeVerdict` from [02-llm-as-judge](../02-llm-as-judge/main.py), logs run metrics to `eval_history.jsonl`, and prints a per-case delta report to catch regressions.

## How to Run

```bash
python 06-evaluation/04-regression-suite/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Evaluate named prompt versions against a fixed Golden Dataset with a frozen judge rubric, persist structured run metrics to `eval_history.jsonl`, and report per-case improvements vs. regressions.
2. **What Can Go Wrong:**
   - **Prompt whack-a-mole:** Fixing one edge case breaks existing working cases unless the full dataset is re-run.
   - **Moving goalposts:** Changing the judge rubric and the candidate prompt simultaneously invalidates baseline comparisons.
   - **No historical trail:** Ephemeral console output makes quality trends invisible over time.
3. **Success Criteria:**
   - Both `v1_naive` and `v2_strict` summaries are appended to `eval_history.jsonl`.
   - The delta report clearly shows pass rate, average faithfulness/completeness, hallucination counts, and flags any `[REGRESSION!]` or `[IMPROVED]` cases.

## What We Learned (Observed From Live Run)

- Both `v1_naive` and `v2_strict` scored `4/4 (100%)` on faithfulness/completeness (`5.0/5`), with `v2_strict` running slightly faster (`15878.2ms` vs `16876.9ms`).
- Inspecting `eval_history.jsonl` revealed a subtle difference missed by the general rubric: on `ooc_graphql`, `v1_naive` answered `"No, the provided context does not indicate..."` (a soft `"No"` rather than `"I don't know"`) and omitted `[source]` citations, whereas `v2_strict` followed the exact refusal contract (`"I don't know based on the provided docs."`).
- **Takeaway:** Combine LLM-as-Judge (semantic quality) with deterministic checks (e.g., regex for `[filename.txt]` citations or exact refusal strings) when format rules matter.
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

