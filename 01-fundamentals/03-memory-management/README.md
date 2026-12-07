# Quest 3 · Sliding Window Memory (`03-memory-management`)

Demonstrates short-term **Sliding Context Window** memory (`SlidingWindowMemoryAgent`) and shows directly how naive message truncation causes the agent to forget early user facts.

## Files

- `main.py` — Keeps only the latest `max_messages=4` messages in `self.memory`, demonstrating retention of recent turns and loss of Turn 1 (`"My name is Alice"`).

## How to Run

```bash
python 01-fundamentals/03-memory-management/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Bound prompt size across multi-turn conversations by retaining only a fixed window of recent messages alongside the `SystemMessage`.
2. **What Can Go Wrong:**
   - Naive slicing can sever an `AIMessage(tool_calls=...)` from its `ToolMessage`, causing provider API errors.
   - Important early constraints or user identity facts fall off the window silently.
3. **Success Criteria:**
   - Token growth stays capped while recent conversational context remains coherent.
