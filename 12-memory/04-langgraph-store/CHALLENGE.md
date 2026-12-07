# Challenge 12-04 · Multi-User Namespace Isolation & Preference Update Across Threads

> **Domain:** Adaptive Coding / Study Mentor · **Builds on:** [main.py](main.py)

## Why This Matters

Real multi-tenant agents serve thousands of learners simultaneously, and learners *change their minds* (e.g., switching from `"prefer Rust analogies"` to `"prefer Go analogies"` or marking a previously missed topic as `"mastered"`).

## Your Mission

1. **Multi-User Isolation Test:**
   - Add a second user (`user_id="maya"`) who prefers `"visual ASCII diagrams"` and struggles with `"SQL window functions"`.
   - Assert via `store.search(("mentors", "maya", ...))` and `store.search(("mentors", "alex", ...))` that Maya's queries never return Alex's notes, and vice versa.
2. **Preference Update & Contradiction Resolution:**
   - In Thread 3 for `"alex"`, send `"Actually, I've switched to TypeScript lately — use TypeScript analogies from now on instead of Rust."`
   - Update `extract_and_save_memories` so preferences overwrite/merge cleanly under `("mentors", user_id, "profile")` rather than piling up contradictory entries.
3. **Mastery Decay / Deletion (`store.delete`):**
   - When the learner says `"I finally mastered asyncio.gather!"`, delete or mark that mistake record resolved via `store.delete(...)` and verify Thread 4 no longer surfaces it in `store.search`.
