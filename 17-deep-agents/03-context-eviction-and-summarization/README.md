# Lesson 17-03 · Context Eviction (`/large_tool_results/`) & Targeted `grep` / `read_file`

> **Domain:** Large Log & Dataset Explorer · **Concepts:** `FilesystemMiddleware` Automatic Tool-Result Eviction (`tool_token_limit_before_evict=20000`), `/large_tool_results/`, Targeted `grep` + `read_file(offset, limit)`, Context Compression

Demonstrates DeepAgents' built-in defense against **context explosion** when tools return massive logs or datasets. When a tool output exceeds `tool_token_limit_before_evict` (default `20,000` tokens), `FilesystemMiddleware` automatically evicts the raw payload to `/large_tool_results/<tool_call_id>` inside the VFS, replaces the `ToolMessage` with a compact head/tail summary + file path, and lets the agent drill in cleanly using `grep` and `read_file(offset, limit)`.

## Files

- `main.py` — Runs `create_deep_agent` on a `1,200`-line (~110KB) synthetic `checkout-prod` log dump containing 3 buried `CRITICAL` incidents (`lines 412, 789, 1044`), inspecting the evicted `/large_tool_results/` file and the agent's targeted `grep`/`read_file` recovery loop.
- `CHALLENGE.md` — Unsolved follow-up challenge for processing `5 × 50KB` log dumps under strict token limits.

## How to Run

```bash
python 17-deep-agents/03-context-eviction-and-summarization/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Handle a >100KB tool output via DeepAgents' automatic eviction to `/large_tool_results/`, locate all 3 buried `CRITICAL` incidents using `grep`/`read_file`, and report exact line numbers and error codes without overflowing the model context.
2. **What Can Go Wrong:**
   - **Disabling eviction or returning unfiltered dumps to plain `create_agent`:** Stuffing 110KB+ raw logs directly into `messages` spikes latency/cost and triggers "lost in the middle" misses at lines `412` and `789`.
   - **Calling `read_file` without `offset`/`limit` on an evicted file:** Reading the entire evicted file puts the 110KB payload right back into context! Agents should `grep` first, then `read_file` on a small line window.
3. **Success Criteria:**
   - `fetch_service_log_dump` emits >100KB raw output, which `FilesystemMiddleware` evicts to `/large_tool_results/...`.
   - Evicted `ToolMessage` stays compact (<3KB), and the agent identifies all 3 `CRITICAL` incidents (`ERR_DB_DEADLOCK_77`, `ERR_REDIS_SPLIT_19`, `ERR_STRIPE_TIMEOUT_54`) accurately via `grep` / `read_file`.

## What We Learned (Observed From Live Run)

- **98.2% context savings via automatic eviction:** `fetch_service_log_dump` returned `122,484` raw chars (`1,200` lines), which `FilesystemMiddleware` auto-evicted to `/large_tool_results/call_...` and replaced with a `1,737`-char pointer `ToolMessage`.
- **Critical `grep` `output_mode` gotcha:** `deepagents`' `grep` defaults to `output_mode="files_with_matches"` (which returns *only* the file path—causing Gemini to loop 30+ times and miss the incidents!). Instructing `grep(..., output_mode="content")` cut execution from `44s` / `0/3` hits down to **`12s` / 1 `grep` call (`459` chars) / `3/3` exact lines** (`412`, `789`, `1044`).
- 5× 50KB multi-service log correlation challenge saved in [CHALLENGE.md](CHALLENGE.md).
