# Phase 5.3.3 · Concurrent Subagents (`03-concurrent-subagents`)

Async **Orchestrator-Worker** multi-agent pipeline: an Orchestrator decomposes a goal into 3 self-contained specialist tasks via structured output, executes all 3 worker LLM agents concurrently with `asyncio.gather` + `asyncio.Semaphore`, benchmarks sequential vs. concurrent latency, and synthesizes one unified executive brief.

## How to Run

```bash
python 07-async/03-concurrent-subagents/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Plan 3 independent specialist subtasks, dispatch workers concurrently with bounded `asyncio.gather(..., return_exceptions=True)`, measure real sequential vs. concurrent LLM latency speedup, and synthesize immutable `WorkerOutput` results into one brief.
2. **What Can Go Wrong:**
   - **Under-specified worker tasks:** Isolated workers lack conversation history unless the Orchestrator includes complete self-contained instructions.
   - **Shared mutable state races:** Mutating shared containers across concurrent workers introduces subtle ordering/overwrite bugs.
   - **Rate-limit spikes:** Launching unrestricted concurrent LLM requests risks `429` throttling without an `asyncio.Semaphore`.
3. **Success Criteria:**
   - Concurrent `asyncio.gather` execution beats sequential worker execution on live Gemini calls.
   - All 3 specialist perspectives are cleanly merged in the final executive summary.

## What We Learned (Observed From Live Run)

- **Exact `max(worker_times)` scaling:** Individual workers took `9.03s`, `9.27s`, and `6.69s`. Sequential execution took `23.19s` vs. `9.27s` concurrent (**2.50x speedup**).
- **Structured planning keeps workers focused:** Using `with_structured_output(OrchestratorPlan)` guaranteed 3 self-contained `WorkerTask` briefs with zero prompt overlap.
- **Immutable `WorkerOutput` prevents races:** Each worker returned a frozen dataclass containing either its report or `error`, making the final synthesis clean and deterministic.
- Quest 7 async upgrade saved in [CHALLENGE.md](CHALLENGE.md).

