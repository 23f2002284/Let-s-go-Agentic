# Quest 10 · Stateful Graphs & Checkpointing (`02-stateful-graphs`)

Introduces LangGraph's `StateGraph`, `TypedDict` state with `add_messages`, `MemorySaver` checkpointer, `thread_id` persistence across turns, and `get_state_history()`.

## Files

- `main.py` — Compiles a stateful conversation graph, runs two turns under `"user_session_123"`, and prints saved checkpoint history.

## How to Run

```bash
python 04-production-and-control/02-stateful-graphs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Persist graph state across super-steps keyed by `thread_id` so conversations survive across turns and checkpoints can be inspected.
2. **What Can Go Wrong:**
   - `MemorySaver` vanishes when the Python process exits (addressed by `SqliteSaver` in `04-03-durable-hitl-sqlite`).
   - Reusing the same `thread_id` across different users leaks conversation history.
3. **Success Criteria:**
   - Turn 2 recalls Turn 1 (`"Captain Picard"`) via checkpointed state, and `get_state_history()` returns multiple snapshots.
