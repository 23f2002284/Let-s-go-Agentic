# Lesson 18-03 · FastAPI SSE Agent Server (`astream_events` + `POST /threads/{id}/resume`)

> **Domain:** Production Ops API · **Concepts:** FastAPI `lifespan` + `AsyncSqliteSaver`, `StreamingResponse` (`text/event-stream`), `astream_events(..., version="v2")`, `GET /threads/{id}`, `POST /threads/{id}/resume` (`Command(resume=...)`)

Demonstrates how to wrap a durable LangGraph HITL agent inside a production **FastAPI Server-Sent Events (SSE)** microservice:
- `AsyncSqliteSaver` is initialized in FastAPI's `lifespan` so thread state survives server restarts.
- `POST /threads/{id}/stream` streams live LLM tokens (`event: token`), node transitions (`event: node`), and `interrupt()` pauses (`event: interrupt`) as real SSE frames.
- `GET /threads/{id}` exposes current checkpointed state (`next_nodes`, `pending_interrupts`).
- `POST /threads/{id}/resume` accepts the operator's JSON decision, injects `Command(resume=...)`, and streams the remainder of the workflow to `event: done`.

## Files

- `main.py` — Defines the FastAPI SSE service + `AsyncSqliteSaver` graph (`plan_rollout` → `approval_gate` → `execute_deploy` / `abort_deploy`), and runs an end-to-end `uvicorn` + `httpx` streaming client demo by default (or `--serve` to run standalone).
- `CHALLENGE.md` — Unsolved follow-up challenge for building a resilient SSE client + rejection/re-resume flow with disconnect safety.

## How to Run

```bash
python 18-multimodal-and-serving/03-fastapi-sse-agent-server/main.py
```

Or run the API server standalone for `curl` / browser testing:

```bash
python 18-multimodal-and-serving/03-fastapi-sse-agent-server/main.py --serve --port 8000
```

## Senior Engineer Contract

1. **Job Contract:** Serve a durable HITL LangGraph workflow over FastAPI SSE (`POST /threads/{id}/stream`, `GET /threads/{id}`, `POST /threads/{id}/resume`) backed by `AsyncSqliteSaver`, verifying live token streaming, clean `interrupt` emission, and HTTP resume to completion.
2. **What Can Go Wrong:**
   - **Using sync `SqliteSaver` inside async FastAPI handlers:** Blocks the event loop or raises thread-affinity errors; use `AsyncSqliteSaver.from_conn_string(...)` inside `lifespan`.
   - **Closing SSE without emitting the `interrupt` payload:** Clients waiting on a stream need an explicit `event: interrupt` frame containing the approval details so their UI knows to render Approve/Reject buttons.
   - **Buffering SSE frames:** Ensure each SSE event ends with `\n\n` and `Cache-Control: no-cache` headers so proxies and browsers flush tokens immediately.
3. **Success Criteria:**
   - `POST /threads/ops-prod-77/stream` streams live `token` events followed by `event: interrupt` for `approval_gate`.
   - `GET /threads/ops-prod-77` reports `status="interrupted"` and `next_nodes=["approval_gate"]`.
   - `POST /threads/ops-prod-77/resume` streams `execute_deploy` completion and `event: done`, leaving `status="completed"`.

## What We Learned (Observed From Live Run)

- **`AsyncSqliteSaver` inside FastAPI `lifespan` works cleanly across async endpoints:** `POST /threads/ops-prod-77/stream` streamed Gemini canary plan tokens over real HTTP SSE (`uvicorn` + `httpx`), paused at `approval_gate` (`event: interrupt`), and `POST /threads/ops-prod-77/resume` resumed from SQLite to `deploy_status="deployed"`.
- **Inspecting `aget_state(config)` after `astream_events`:** Checking `snapshot.tasks[...].interrupts` at the end of the SSE generator lets the server emit an explicit `event: interrupt` vs `event: done` frame so clients know immediately whether to wait for approval or finish.
- Idempotent double-resume `409 Conflict` & rejection `pytest` challenge saved in [CHALLENGE.md](CHALLENGE.md).
