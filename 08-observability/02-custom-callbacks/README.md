# Phase 5.4.2 · Custom Callbacks (`02-custom-callbacks`)

Implements `CostAndLatencyCallback(BaseCallbackHandler)` to capture per-step latency, token usage (`input_tokens` / `output_tokens`), and estimated USD cost across every LLM and tool call in a LangGraph run — plus an active budget guard.

## How to Run

```bash
python 08-observability/02-custom-callbacks/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Attach a reusable `CostAndLatencyCallback` via `config={"callbacks": [tracker]}` that records per-step latency keyed by `run_id`, extracts token counts from Gemini `usage_metadata`, calculates USD cost, and enforces an optional `budget_usd` ceiling.
2. **What Can Go Wrong:**
   - **Shared `start_time` overwrite:** Overlapping parallel calls corrupt timings unless `_inflight` is keyed by `run_id`.
   - **Zero token counts:** Checking only `response.llm_output` misses token metrics stored on `generation.message.usage_metadata`.
   - **Leaked inflight entries:** Failing to implement `on_llm_error` / `on_tool_error` drops error step timings.
3. **Success Criteria:**
   - Prints every LLM and Tool step with latency (`ms`), token counts, and USD cost, ending with a non-zero verified total.

## What We Learned (Observed From Live Run)

- **Silent dependency bug caught by assertion:** `assert tracker.total_tokens[0] > 0` initially failed (`in=0, out=0`) because `google-ai-generativelanguage==0.6.15` lacked `thoughts_token_count`, causing `langchain-google-genai`'s `except AttributeError: lc_usage = None` to drop `usage_metadata`. Upgrading to `google-ai-generativelanguage>=0.7,<1` (`0.12.1`) fixed token telemetry immediately.
- **Context growth per turn is visible:** Input tokens grew across the 3 LLM turns (`524 -> 588 -> 688`) as `ToolMessage` outputs accumulated in state (`total: 1800 in / 281 out`, `$0.000439`).
- Quest 5 cost-tracking challenge saved in [CHALLENGE.md](CHALLENGE.md).

