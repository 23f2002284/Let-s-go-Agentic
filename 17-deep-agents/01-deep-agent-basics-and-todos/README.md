# Lesson 17-01 · DeepAgents Basics (`create_deep_agent` + `TodoListMiddleware` / `write_todos`)

> **Domain:** Repo Migration Planner · **Concepts:** `deepagents.create_deep_agent`, `TodoListMiddleware` (`write_todos`), Structured Long-Horizon Planning, Streaming Todo Transitions

Introduces the **DeepAgents (`deepagents`)** harness. Unlike thin ReAct agents that "wing it" step-by-step and forget earlier goals mid-run, `create_deep_agent` pairs filesystem/subagent/summarization middleware with `TodoListMiddleware` (`write_todos`), giving the agent an explicit mutable checklist (`pending` → `in_progress` → `completed`) in graph state.

## Files

- `main.py` — Builds a Repo Migration Planner with `create_deep_agent(..., middleware=[TodoListMiddleware()])` to plan and execute a 3-module migration (`auth_legacy.py`, `orders_api.py`, `config_loader.py`), streaming `write_todos` updates live and verifying all todos reach `completed`.
- `CHALLENGE.md` — Unsolved follow-up challenge for dynamic long-horizon plan adaptation when mid-run tests fail.

## How to Run

```bash
python 17-deep-agents/01-deep-agent-basics-and-todos/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Equip `create_deep_agent` with `TodoListMiddleware()`, require it to plan a multi-step migration via `write_todos` before running migrations, update checklist progress across tool steps, and finish with all todos marked `completed`.
2. **What Can Go Wrong:**
   - **Assuming `write_todos` is mounted automatically in `deepagents>=0.7`:** In `deepagents 0.7.x`, `create_deep_agent` mounts `FilesystemMiddleware`, `SubAgentMiddleware`, and `SummarizationMiddleware` by default, so you must include `TodoListMiddleware()` in `middleware=[...]` (or use a harness profile that includes it) to expose `write_todos`.
   - **Stale todo list at completion:** Without explicit instructions to mark todos `completed` as work finishes, models sometimes execute all tools and leave `todos` stuck in `in_progress`.
3. **Success Criteria:**
   - Agent calls `write_todos` upfront with structured migration tasks, executes `audit_legacy_module` + `apply_migration_patch` + `run_smoke_tests`, and finishes with `result["todos"]` showing every step `completed`.

## What We Learned (Observed From Live Run)

- **Explicit `TodoListMiddleware()` required in `deepagents 0.7.46`:** Inspecting `create_deep_agent`'s default tools showed `['ls', 'read_file', 'write_file', 'edit_file', 'delete', 'glob', 'grep', 'execute', 'task']` — `write_todos` is mounted by adding `middleware=[TodoListMiddleware()]`.
- **Clean progressive state machine:** Streaming `stream_mode="updates"` observed `5` sequential `write_todos` transitions (`pending` → `in_progress` → `completed`) across `auth_legacy.py`, `orders_api.py`, `config_loader.py`, and `run_smoke_tests` before finishing with `TESTS_PASSED`.
- Mid-run test-failure plan adaptation challenge saved in [CHALLENGE.md](CHALLENGE.md).
