# Challenge 24-02 · Automated `MAST` Trace Auditor & `ReWOO` Latency Optimizer

> **Domain:** Incident Post-Mortem & Cost Control · **Builds on:** [main.py](main.py)

## Why This Matters

Production multi-agent bots silently burn 3× token budgets repeating tool calls (`FM-1`), ignoring reviewer warnings (`FM-2`), or calling an LLM after every lookup (`ReAct` latency) when tasks have deterministic tool dependencies.

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched) using the helpers from `main.py`:

1. **Extend `diagnose_mast_failures` With Goal-Conflict (`FM-2.3`) & Loop Detection (`FM-3.2`):**
   - Inspect a 6-turn trace between a `Planner`, `CostGuard`, and `Executor` where two agents fight over contradictory goals or loop more than twice on the same unverified step.
2. **Convert a 4-Step Sequential `ReAct` Investigation Into a `ReWOOPlan`:**
   - Wire tools (`get_alert`, `get_service_owner`, `get_recent_deploy`, `check_canary_metrics`) where steps `#E2` and `#E3` both depend on `#E1`, and `#E4` depends on `#E3`.
   - Measure total LLM calls (`2` vs `5` in ReAct) and verify `#E1`/`#E3` variable resolution.
3. **Topology Router Gate + `pytest`:**
   - Use `recommend_agent_topology(...)` to auto-select `single_agent` vs `multi_agent` before launching execution, backed by 3 deterministic `pytest` checks.
