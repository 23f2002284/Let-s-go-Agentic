# Lesson 16-04 · LangGraph Functional API (`@entrypoint` + `@task` Durable Replay)

> **Domain:** Invoice & Tax Batch Runner · **Concepts:** `@entrypoint(checkpointer=...)`, `@task` Checkpointed Futures, Deterministic Replay Around `interrupt()`, `previous` State Continuity

Demonstrates LangGraph's **Functional API** (`@entrypoint` + `@task`) backed by `SqliteSaver`. Instead of building an explicit `StateGraph` of nodes and edges, you write normal Python control flow (`for` loops, `if/else`, `interrupt()`) inside an `@entrypoint`. Each `@task` invocation is checkpointed as a durable future, so when the workflow pauses on `interrupt()` and resumes later (even in a new process), completed `@task`s never re-run.

## Files

- `main.py` — Runs an Invoice & Tax Batch Runner across two `SqliteSaver`-backed steps (`--phase start` → `interrupt()` → `--phase resume` with `Command(resume=...)` across separate subprocesses), plus a `previous` state continuity turn, proving via a SQLite `task_audit` table that Step 1 & Step 2 `@task`s each execute **exactly once**.
- `CHALLENGE.md` — Unsolved follow-up challenge for crashing mid-run on Step 2, resuming, and proving Step 1 side effects never re-run.

## How to Run

```bash
python 16-langgraph-advanced/04-functional-api-durable-tasks/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Wrap non-deterministic or side-effecting steps (LLM tax classification, DB/API calls) in `@task`, orchestrate them inside `@entrypoint(checkpointer=SqliteSaver)`, pause for CFO sign-off via `interrupt()`, and prove zero duplicate task execution on `Command(resume=...)`.
2. **What Can Go Wrong:**
   - **Putting side effects directly inside `@entrypoint` outside `@task`:** Unwrapped code inside `@entrypoint` (like `requests.post` or `datetime.now()` decisions) re-executes on every replay! Always isolate I/O and non-determinism inside `@task`.
   - **Non-deterministic task ordering on replay:** Changing which `@task`s are called before `interrupt()` based on non-checkpointed variables breaks replay alignment.
   - **Forgetting `.result()` on `@task` futures:** Calling a `@task` returns a `SyncAsyncFuture`, not the raw return value—always call `.result()` (or fan out a list of futures first, then `[f.result() for f in futures]`).
3. **Success Criteria:**
   - Process A executes `parse_invoice_batch` (count=1) and `classify_tax_jurisdiction` (count=1), pauses at `interrupt()` for CFO approval, and exits.
   - Process B resumes via `Command(resume={"approved": True})` from SQLite, executes `file_tax_return` (count=1), and `task_audit` proves `parse_invoice_batch=1`, `classify_tax_jurisdiction=1`, `file_tax_return=1`.

## What We Learned (Observed From Live Run)

- **Zero duplicate `@task` execution across 4 OS processes:** Across 2 batches (`4` separate Python PIDs: `21680`, `21836`, `2372`, `11332`), `task_audit.sqlite3` recorded `{'classify_tax_jurisdiction': 2, 'file_tax_return': 2, 'parse_invoice_batch': 2}` — Tasks 1 & 2 replayed straight from `SqliteSaver` on both resumes without calling Gemini or re-parsing.
- **`entrypoint.final(value=..., save=...)` + `previous`:** Batch 1 saved `cumulative_tax_filed_usd=725.0`, and Batch 2 automatically received it via `previous` on the same `thread_id`, updating the cumulative total to `1087.5`.
- Mid-run Step 2 crash & resume verification challenge saved in [CHALLENGE.md](CHALLENGE.md).
