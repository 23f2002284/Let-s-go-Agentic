# Quest 7 · Orchestrator-Worker (`01-orchestrator-workers`)

Implements a hierarchical **Leader + Specialized Workers** architecture (`OrchestratorAgent` on `gemini-2.5-pro` delegating JSON tasks to `WorkerAgent`s on `gemini-2.5-flash`).

## Files

- `main.py` — Delegates subtasks across `Researcher`, `Writer`, and `Translator` workers and compiles their accumulated outputs.

## How to Run

```bash
python 03-multi-agent/01-orchestrator-workers/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Decompose a complex multi-skill goal into self-contained worker assignments and synthesize the results.
2. **What Can Go Wrong:**
   - Orchestrator invents a worker name not in `available_workers`.
   - Sequential execution wastes wall-clock time on independent tasks (addressed later in `07-async/03-concurrent-subagents`).
3. **Success Criteria:**
   - Every delegated task maps to a registered worker and preserves context across stages.
