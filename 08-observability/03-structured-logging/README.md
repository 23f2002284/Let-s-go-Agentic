# Phase 5.4.3 · Structured JSON Logging (`03-structured-logging`)

Emits machine-queryable JSON-Lines (`agent_runs.jsonl`) for every agent lifecycle event (`run_started`, `step_completed`, `run_finished`) correlated by `run_id`, then aggregates metrics directly from the log file.

## How to Run

```bash
python 08-observability/03-structured-logging/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Emit valid JSON-line events for every agent run and internal LLM/tool step (reusing `CostAndLatencyCallback`), then parse `agent_runs.jsonl` to report aggregate runs, steps, latency, cost, and error counts.
2. **What Can Go Wrong:**
   - **Plain-text pollution:** Mixing unformatted `print()` lines into `.jsonl` breaks downstream JSON parsers.
   - **Missing correlation ID:** Logging steps without `run_id` makes multi-user or concurrent traces impossible to group.
   - **Swallowed tool failures:** Note that when our LangGraph `tools_node` catches an exception and returns `"ToolError: ..."` as a `ToolMessage`, `on_tool_end` sees a string return (`status="ok"`) rather than `on_tool_error` — so structured tool-error detection often needs explicit status parsing!
3. **Success Criteria:**
   - `agent_runs.jsonl` parses cleanly line-by-line into JSON dicts and aggregates accurately across both runs.

## What We Learned (Observed From Live Run)

- Across 2 live queries (`ws_alpha99` + `ws_missing_99`), `agent_runs.jsonl` captured `12` structured JSON events across `8` steps (`avg_run_ms=3461.4`, `total_cost_usd=$0.000832`, `tool_errors=1`).
- Because `tool.invoke(...)` emits `on_tool_error` internally before `tools_node` catches the `LookupError` to build a recovery `ToolMessage`, `CostAndLatencyCallback` still logged the failed lookup cleanly!
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

