# Challenge 16-04 · Kill Mid-Run on Step 2, Resume & Prove Step 1 Side Effect Never Re-Runs

> **Domain:** Invoice & Tax Batch Runner · **Builds on:** [main.py](main.py)

## Why This Matters

In real batch pipelines, crashes don't only happen cleanly at `interrupt()` — Step 2 raises a transient `ConnectionResetError` or gets killed mid-run *after* Step 1 already charged a fee or wrote to an external ledger. `@task` + `RetryPolicy` + `SqliteSaver` let you resume the exact `thread_id` (`app.invoke(None, config)`) without re-running Step 1!

## Your Mission

1. **Simulate a Mid-Run Crash on Step 2 (`calculate_withholding_tax`):**
   - Add a `side_effect_ledger` counter for Step 1 (`lock_batch_snapshot`).
   - On the first run of `thread_id="batch-crash-01"`, have Step 2 raise `RuntimeError("Simulated worker OOM kill on Step 2")` *after* Step 1 succeeds and checkpoints.
2. **Resume From Checkpoint (`app.invoke(None, config)` or `RetryPolicy`):**
   - Catch the simulated crash in a runner harness, toggle the fault flag off, and re-invoke the `@entrypoint` on the **same `thread_id`** (`app.invoke(None, config)` or re-entering `entrypoint` via checkpoint recovery — check how `langgraph.func` replays completed `@task`s!).
3. **Assert Exact-Once Step 1 Execution:**
   - Assert `side_effect_ledger["lock_batch_snapshot"] == 1` even though the `@entrypoint` entered twice across the crash and recovery!
