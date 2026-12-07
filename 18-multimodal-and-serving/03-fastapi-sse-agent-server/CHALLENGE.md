# Challenge 18-03 · End-to-End Client Pause on `interrupt()` → HTTP Resume → Completion

> **Domain:** Production Ops API · **Builds on:** [main.py](main.py)

## Why This Matters

In production, clients drop connections mid-stream, reject deployments with a reason, or fire duplicate `/resume` requests when an operator double-clicks "Approve". Your FastAPI SSE server needs clean error handling, `Last-Event-ID` / idempotent state checks, and rejection support!

## Your Mission

1. **Reject & Idempotent Double-Resume Protection (`POST /threads/{id}/resume`):**
   - Check `await agent.aget_state(config)` *before* calling `astream_events(Command(resume=...))`: if the thread is **not** currently interrupted (e.g., already completed or unknown `thread_id`), return `HTTP 409 Conflict` (`{"detail": "Thread has no pending interrupt"}`) instead of corrupting state!
2. **Rejection Path + Audit Endpoint (`GET /threads/{id}/history`):**
   - Add `GET /threads/{id}/history` returning checkpoint snapshots (`aget_state_history`) so an ops dashboard can inspect every transition.
   - Write an automated `pytest` E2E test (`httpx.AsyncClient`) verifying:
     - **Flow A (Approve):** `stream` -> `interrupt` -> `resume(approved=True)` -> `done` -> second `resume` returns `409 Conflict`.
     - **Flow B (Reject):** `stream` -> `interrupt` -> `resume(approved=False)` -> `abort_deploy` -> `deploy_status == "aborted"`.
