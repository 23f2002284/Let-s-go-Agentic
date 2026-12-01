# Challenge 6.9: Cost-Aware Orchestrator-Worker Benchmark

> Saved for later — complete after finishing the core modules!
> (Maps directly to Phase 6.4's Challenge in `MASTER_PLAN.md`!)

## Your Mission

1. Plug `route_and_answer` into your **Orchestrator-Worker** pipeline (`03-multi-agent/01-orchestrator-workers/main.py` or `07-async/03-concurrent-subagents/main.py`).
2. Log which model (`gemini-2.5-flash` vs `gemini-2.5-pro`) handled each subtask across **10 diverse runs**, and measure total USD cost vs. running all workers on `gemini-2.5-pro`!
