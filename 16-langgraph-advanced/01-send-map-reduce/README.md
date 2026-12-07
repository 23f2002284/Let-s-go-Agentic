# Lesson 16-01 · Dynamic Map-Reduce with `Send(...)` & Reducer State

> **Domain:** Multi-File Codebase Auditor · **Concepts:** `langgraph.types.Send`, Dynamic Parallel Fan-Out ($N$ determined at runtime), Isolated Worker Payloads, `Annotated[list, operator.add]` Reducers

Demonstrates LangGraph's **Map-Reduce** pattern using `Send(...)`. When the number of items $N$ isn't known at graph-compile time (such as auditing an arbitrary set of discovered source files), a conditional edge returns `[Send("audit_file", {...}) for f in files]`. LangGraph spawns $N$ parallel `audit_file` worker executions in one superstep, merges their outputs via an `operator.add` reducer, and runs `reduce_report` once all $N$ workers finish.

## Files

- `main.py` — Dynamically discovers 4 Python lesson files in this repository, fans out $N=4$ parallel `audit_file` Gemini workers via `Send(...)`, merges structured `FileAudit` findings via `operator.add`, and synthesizes a consolidated security & reliability report.
- `CHALLENGE.md` — Unsolved follow-up challenge for dynamic $N$-file AST complexity + security audit map-reduce.

## How to Run

```bash
python 16-langgraph-advanced/01-send-map-reduce/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Discover target files at runtime, dispatch one parallel `Send("audit_file", payload)` per file, accumulate structured findings via an `operator.add` reducer, and synthesize a single cross-file report in `reduce_report`.
2. **What Can Go Wrong:**
   - **Missing reducer on `findings`:** Without `Annotated[list[dict], operator.add]`, parallel `Send` workers writing to the same state key trigger `InvalidUpdateError`.
   - **Sending the entire graph state inside every `Send(...)`:** Passing huge shared lists inside each worker's `Send` payload bloats prompts and checkpoints; send only the isolated slice (`file_path`, `code`) that worker owns.
   - **Zero-file edge case:** If `discover_files` finds `0` files, returning `[]` from the `Send` router skips workers cleanly (or route explicitly to `reduce_report` so the graph still terminates gracefully).
3. **Success Criteria:**
   - `discover_files` finds all 4 target files dynamically and logs `Fan-out N=4 parallel Send(...) workers`.
   - Each `audit_file` worker returns a structured `FileAudit` (`severity`, `summary`, `top_recommendation`).
   - `reduce_report` waits for all 4 workers and prints a consolidated Markdown summary sorted by severity.

## What We Learned (Observed From Live Run)

- **True parallel Map-Reduce speedup:** The 4 `audit_file` workers took `2.74s`, `2.74s`, `3.23s`, and `3.30s` individually, finishing in **`3.32s`** wall-clock time (`~3.6x` faster than sequential `12.01s`).
- **`operator.add` reducer handles parallel writes cleanly:** All 4 concurrent `Send` invocations wrote into `findings` in a single superstep without `InvalidUpdateError`.
- **Context slicing matters:** Slicing source files to `4,000` chars initially caused a false truncation finding; increasing the read budget to `12,000` chars eliminated false positives.
- Dynamic directory AST + complexity two-pass audit challenge saved in [CHALLENGE.md](CHALLENGE.md).
