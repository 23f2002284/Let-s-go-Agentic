# Lesson 07-04 · LangGraph Streaming Modes & `astream_events(..., version="v3")`

> **Domain:** Live ETL / Data Pipeline Monitor · **Concepts:** `stream_mode=["updates", "messages", "custom"]`, `subgraphs=True`, `get_stream_writer()`, `astream_events(..., version="v3")`

Demonstrates multi-channel real-time observability in LangGraph. A parent monitoring graph wraps a nested ETL subgraph (`extract_batch` → `transform_batch`) and streams three concurrent channels simultaneously: node state diffs (`"updates"`), live LLM tokens (`"messages"`), and custom progress telemetry (`"custom"` via `get_stream_writer()`), followed by an `astream_events(..., version="v3")` trace pass.

## Files

- `main.py` — Runs two async streaming passes over an ETL pipeline monitor graph with a nested `etl_worker` subgraph:
  1. Multi-mode streaming (`stream_mode=["updates", "messages", "custom"]`, `subgraphs=True`) unpacking `(namespace, mode, chunk)`.
  2. Low-level `app.astream_events(..., version="v3")` event inspection.
- `CHALLENGE.md` — Unsolved follow-up challenge for building a dual consumer (live token stream + subgraph progress bar).

## How to Run

```bash
python 07-async/04-langgraph-streaming-modes/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Stream custom ETL progress events from inside a nested subgraph, state updates per node, and live Gemini tokens in a single `astream()` pass, plus inspect `astream_events(..., version="v3")`.
2. **What Can Go Wrong:**
   - **Wrong tuple unpacking shape:** Passing a single string `stream_mode="updates"` yields `chunk`, a list `stream_mode=[...]` yields `(mode, chunk)`, and adding `subgraphs=True` yields `(namespace, mode, chunk)`. Mismatching tuple unpacking crashes at runtime.
   - **Token blocks instead of plain strings:** In `langchain-google-genai>=4`, `AIMessageChunk.content` can be a list of content parts (`[{"type": "text", "text": "..."}]`); always normalize chunks before printing or forwarding over SSE.
   - **Calling `get_stream_writer()` outside a runnable graph:** Only works inside LangGraph node/tool execution; calling it in standalone helpers without a graph context fails or no-ops depending on configuration.
3. **Success Criteria:**
   - Part 1 prints `[CUSTOM]` events with non-empty `namespace` (`etl_worker:...`), `[UPDATE]` deltas for both subgraph and root nodes, and incremental `[TOKEN]` output from `summarize_run`.
   - Part 2 completes `astream_events(..., version="v3")` using `AsyncGraphRunStream` (`run.messages` + `msg_stream.text` + `await run.output()`).

## What We Learned (Observed From Live Run)

- **Multi-mode + `subgraphs=True` 3-tuples:** `app.astream(..., stream_mode=["updates", "messages", "custom"], subgraphs=True)` yielded `(namespace, mode, chunk)` cleanly — `etl_worker:<uuid>` carried subgraph `"custom"` telemetry (`pct=10..85`) and `"updates"`, while `root` carried `"messages"` tokens and final `"custom"` `pct=100`.
- **LangGraph 1.2 `version="v3"` is an awaitable `AsyncGraphRunStream`:** Unlike `version="v2"` (which returns an async generator directly), `astream_events(..., version="v3")` is awaited (`async with await app.astream_events(..., version="v3") as run:`) and exposes typed projections (`run.messages` -> `msg_stream.text` streaming `213` chars, plus `await run.output()`).
- Dual consumer progress-bar challenge saved in [CHALLENGE.md](CHALLENGE.md).
