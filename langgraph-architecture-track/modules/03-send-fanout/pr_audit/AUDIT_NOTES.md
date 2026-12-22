# Audit Notes 03 — Root Causes & How to Spot Them

1. **Concurrent writes to a `LastValue` field (`last_checked_by`)**
   - *Bug:* All 3 `Send("run_check", ...)` workers run in the **same superstep** and each returns `"last_checked_by"`. LangGraph raises `InvalidUpdateError: Can receive only one value per step`.
   - *Fix:* Workers must ONLY write to reducer-backed channels (e.g. `results`), or remove the `last_checked_by` write from `run_check` and compute summaries inside `aggregate_checks`.

2. **Empty fan-out (`return []`) silently dead-ends**
   - *Bug:* Returning `[]` produces zero tasks, so `aggregate_checks` never fires and `aggregated` is missing from output.
   - *Fix:* Return `"aggregate_checks"` when `not checks`, and add `"aggregate_checks"` to the conditional edge destinations list (`["run_check", "aggregate_checks"]`).

3. **Missing `defer=True` on aggregator node**
   - *Why it matters:* In complex diamond/multi-wave graphs, `defer=True` ensures the reducer node executes **once** after all pending upstream branches finish.
