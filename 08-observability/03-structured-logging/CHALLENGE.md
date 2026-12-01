# Challenge 5.13: Log-Driven Incident Detective

> Saved for later — complete after finishing the core modules!

## Why This Matters

In production, LangGraph's `tools_node` often catches tool exceptions and returns `"ToolError: ..."` inside a `ToolMessage` so the LLM can recover — which means `on_tool_error` doesn't fire!

## Your Mission

1. Inspect `08-observability/03-structured-logging/agent_runs.jsonl` after Run 2 (`ws_missing_99`). Notice why `tool_errors` reported `0` even though `ws_missing_99` wasn't found!
2. Update `on_tool_end` (or `run_logged_query`) to detect `"ToolError:"` outputs and log `status="soft_tool_error"` with the error message.
3. Write a `find_slowest_step(log_path)` helper that prints the top-1 slowest LLM or Tool call across all logged runs!
