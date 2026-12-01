# Challenge 5.10: Async Upgrade for Quest 7 Orchestrator-Worker

> Saved for later — complete after finishing the core modules!
> (Maps directly to Phase 5.3's Challenge in `MASTER_PLAN.md`!)

## Your Mission

1. Open your original synchronous Quest 7 agent in `03-multi-agent/01-orchestrator-workers/main.py`.
2. Convert its sequential worker execution loop into an `async` pipeline using `await worker.ainvoke(...)` and `asyncio.gather(...)`.
3. Measure and print the wall-clock speedup (`sequential_s / concurrent_s`) across at least 3 workers! (Also unlocks the `⚡ Speed Demon (+100 XP)` achievement in `TODOS.md`.)
