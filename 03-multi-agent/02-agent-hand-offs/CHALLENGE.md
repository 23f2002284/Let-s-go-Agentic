# Challenge 03-02 · Typed Pydantic Hand-off Baton + Anti-Ping-Pong Hop Limit

> **Domain:** Architecture Review · **Builds on:** [main.py](main.py)

## Why This Matters

Round-robin group chat wastes tokens when only one specialist needs to speak next, and passing raw chat dumps loses key constraints. Production hand-offs pass a **compact typed baton** with an explicit next speaker and hop limit.

## Your Mission

1. Define a Pydantic `HandoffBaton` (`current_proposal: str`, `open_risks: list[str]`, `decisions_locked: list[str]`, `next_agent: Literal["Creator", "Critic", "Verifier", "DONE"]`, `handoff_reason: str`).
2. Replace the fixed round-robin loop with **dynamic speaker selection** driven by `baton.next_agent`, passing only the compact `HandoffBaton` instead of the full raw transcript.
3. Enforce `MAX_HOPS = 6` and reject consecutive self-handoffs (`Creator -> Creator`), printing the hop trace (`Creator -> Critic -> Verifier -> DONE`).
