# Challenge 6.7: Dead-Letter Queue & Timeout on Agent Queues

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Add a **3rd agent (`auditor_agent`)** or a message bus router dict (`queues_by_agent: dict[str, asyncio.Queue]`) in `13-protocols/01-message-passing/main.py`.
2. Wrap `await inbox.get()` with `asyncio.wait_for(..., timeout=5.0)` so an unresponsive peer routes undelivered messages to a dead-letter list instead of hanging forever!
