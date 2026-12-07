# Quest 8 · Agent Hand-offs & Group Chat (`02-agent-hand-offs`)

Implements a collaborative **Roundtable Debate** (`Creator`, `Critic`, `Verifier`) reading and appending to a shared `chat_history` until consensus (`"I APPROVE"` from all agents) or `max_rounds`.

## Files

- `main.py` — Orchestrates round-robin discussion via `run_group_chat()` on a design challenge.

## How to Run

```bash
python 03-multi-agent/02-agent-hand-offs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Coordinate multiple agent personas over shared conversation state with a clear consensus exit condition.
2. **What Can Go Wrong:**
   - Unstructured text hand-offs bloat history and force downstream agents to re-read noisy debate turns.
   - Agents can ping-pong indefinitely without strict round caps or structured routing.
3. **Success Criteria:**
   - Debate terminates cleanly on full approval or at `max_rounds`.
