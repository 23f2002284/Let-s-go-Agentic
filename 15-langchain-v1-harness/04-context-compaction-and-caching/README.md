# Lesson 15-04 · Context Compaction, Offloading, KV-Cache Prefix Stability & `LLMToolSelectorMiddleware`

> **Domain:** SQL & Telemetry Analytics · **Concepts:** Tool-Output Offloading (`@wrap_tool_call`), `ContextEditingMiddleware` (`ClearToolUsesEdit`), Prefix-Stable KV Caching, `LLMToolSelectorMiddleware`

Demonstrates production context engineering with `duckdb` telemetry analytics:
1. **Tool-Output Offloading:** Intercepts oversized `ToolMessage` payloads (>1,500 chars) via `@wrap_tool_call`, saves the full 30KB+ JSON to `artifacts/`, and replaces the in-context message with a tiny summary + `artifact_id` handle.
2. **Prefix-Stable KV-Cache Layout:** Keeps `SystemMessage` + static tool definitions byte-identical across turns (placing volatile timestamps/request IDs in the trailing `HumanMessage` instead of the system prompt) so prefix hashes remain stable.
3. **`ContextEditingMiddleware` (`ClearToolUsesEdit`):** Automatically clears stale `ToolMessage` contents once context crosses a token trigger while keeping the most recent tool output intact.
4. **`LLMToolSelectorMiddleware`:** Prunes a 6-tool catalog down to `max_tools=3` relevant tools (`always_include=["read_offloaded_artifact"]`), highlighting the real architectural trade-off between per-query tool pruning and static KV-cache prefixes.

## Files

- `main.py` — Seeds an in-memory DuckDB `service_telemetry` table (500 rows), runs Part 1 (offloading + `ClearToolUsesEdit` + prefix-stability verification) and Part 2 (`LLMToolSelectorMiddleware` 6 → 3 tool pruning).
- `CHALLENGE.md` — Unsolved follow-up challenge for running a 10-turn heavy-payload SQL agent under a strict token budget.

## How to Run

```bash
python 15-langchain-v1-harness/04-context-compaction-and-caching/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Prevent 30KB+ SQL/trace outputs from blowing up the context window via artifact offloading and `ClearToolUsesEdit`, preserve prefix-hash stability across turns, and demonstrate dynamic tool pruning via `LLMToolSelectorMiddleware`.
2. **What Can Go Wrong:**
   - **Volatile data in `SystemMessage`:** Putting `datetime.now()` or `request_id` at the top of the system prompt busts the LLM provider's KV cache on every single call.
   - **Dynamic tool selection vs KV caching:** `LLMToolSelectorMiddleware` saves tool-schema tokens on massive catalogs (30+ tools), but changing bound tool schemas turn-to-turn invalidates cached prefixes—only enable it when catalog size > cache savings.
   - **Lossy truncation without an artifact handle:** Simply slicing `result[:500]` throws away data permanently; offloading to `artifacts/<id>.json` + `read_offloaded_artifact` preserves full fidelity on demand.
3. **Success Criteria:**
   - Offloading compacts a >25KB DuckDB JSON payload down to <500 chars in `ToolMessage`, saving >95% prompt payload size.
   - `prefix_hash` stays identical across every turn in Part 1.
   - `LLMToolSelectorMiddleware` selects <=3 tools out of 6 in Part 2.

## What We Learned (Observed From Live Run)

- **97%+ payload savings via offloading:** `run_telemetry_sql` (`20,822` chars) and `fetch_slow_trace_dump` (`14,843` chars) compacted to `467` and `468` chars (`97.8%` and `96.8%` saved) with full raw JSON preserved in `artifacts/`.
- **Byte-stable prefix across turns:** Keeping `STATIC_SYSTEM_PROMPT` free of timestamps kept `prefix_sha=f2bbb3d56fa2` identical across all turns in Part 1.
- **`LLMToolSelectorMiddleware` needs exact-name prompt guidance:** Without an explicit `"Return ONLY the exact snake_case tool names"` `system_prompt`, Gemini returned tool descriptions instead of names; with it, Part 2 pruned `6 -> 3` tools cleanly (`269–426` input tokens).
- **Parallel `ToolNode` calls require `DB_CONN.cursor()`:** Sharing a single DuckDB connection across concurrent tool calls raised `ResourceInUseException` until each tool opened its own cursor.
- 10-turn strict token-budget challenge saved in [CHALLENGE.md](CHALLENGE.md).
