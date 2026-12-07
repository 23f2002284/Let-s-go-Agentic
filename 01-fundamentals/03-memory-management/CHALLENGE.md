# Challenge 01-03 · Pinned Invariant Slot + Tool-Pair-Safe Window

> **Domain:** Personal Ops · **Builds on:** [main.py](main.py)

## Why This Matters

Naive `memory[-N:]` truncation either forgets critical constraints ("I am allergic to peanuts" / "Never deploy on Fridays") or splits a tool call from its `ToolMessage` and crashes the LLM call.

## Your Mission

1. Add a **Pinned Facts Slot** (`self.pinned_facts: list[str]`) extracted when the user states identity, constraints, or preferences so Turn 5 still knows `"Alice"` even with `max_messages=4`.
2. Update `add_to_memory` / window slicing so it **never orphans a `ToolMessage`** at index `0` of the trimmed window (if the cut lands between an `AIMessage(tool_calls=...)` and its `ToolMessage`, step the boundary back or drop the pair together).
3. Verify with an automated assertion that Turn 5 correctly recalls Alice's name while `len(agent.memory) <= 4`.
