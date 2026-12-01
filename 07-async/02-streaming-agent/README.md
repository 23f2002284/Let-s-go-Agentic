# Phase 5.3.2 · Streaming Agent (`02-streaming-agent`)

Streams live tool-execution lifecycle events (`on_tool_start` / `on_tool_end`) and LLM output tokens (`on_chat_model_stream`) to the terminal using LangGraph's `astream_events(..., version="v2")`, measuring **Time-to-First-Token (TTFT)** vs. total completion latency.

## How to Run

```bash
python 07-async/02-streaming-agent/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Consume `app.astream_events(version="v2")` over the async tool-using LangGraph agent, surface live tool progress, flush answer tokens to stdout in real time, and report `chunks`, `TTFT`, and `Total` time.
2. **What Can Go Wrong:**
   - **Mixed tool-call & text chunks:** Streaming raw `chunk.content` without filtering `tool_call_chunks` or normalizing block lists can print empty noise or crash on list payloads.
   - **Output buffering:** Omitting `flush=True` hides streaming until a newline is emitted.
   - **TTFT blindness:** Tracking only total latency hides how fast the user actually sees the first word.
3. **Success Criteria:**
   - Tool start/end events appear before the answer begins streaming.
   - Final answer streams progressively across multiple chunks with `TTFT < Total`.

## What We Learned (Observed From Live Run)

- `astream_events(version="v2")` emitted all 3 `[tool start]` and `[tool done]` events cleanly (`tools_node` completed the 3 concurrent calls in `0.613s` around `4473ms`).
- Filtering `tool_call_chunks` prevented intermediate tool-selection turns from printing noise before the final answer began.
- Answer streamed across `4` chunks with **`TTFT=8.448s`** vs **`Total=11.309s`** (~2.86s faster time-to-first-text for the user).
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

