# Lesson 04-03 · Durable HITL with `SqliteSaver`, `interrupt()`, & `Command(resume=...)`

> **Domain:** FinOps Wire Approval · **Upgrades:** `04-production-and-control/01-human-in-the-loop` (`input()`) & `04-02` (`MemorySaver`)

Demonstrates production-grade **durable Human-in-the-Loop (HITL)** using LangGraph's `SqliteSaver` checkpointer, `interrupt()`, and `Command(resume=...)`. Unlike `input()` + `MemorySaver`, paused workflows survive complete Python process exits and resume cleanly in a brand-new OS process from the exact interrupted node.

## Files

- `main.py` — Runs a FinOps wire-approval graph across two separate Python subprocesses (`--phase request` → process exits → `--phase resume`) backed by `wire_approvals.sqlite3`, covering both approval and rejection paths.
- `CHALLENGE.md` — Unsolved follow-up challenge for multi-approver resume and rejection edit loops.

## How to Run

```bash
python 04-production-and-control/03-durable-hitl-sqlite/main.py
```

You can also invoke the two halves manually in separate terminal sessions:

```bash
python 04-production-and-control/03-durable-hitl-sqlite/main.py --phase request --thread wire-manual-1 --prompt "Wire \$25,000 USD to Apex Compute for annual GPU reservation"
python 04-production-and-control/03-durable-hitl-sqlite/main.py --phase resume --thread wire-manual-1 --decision approve --approver "cfo@acme.io"
```

## Senior Engineer Contract

1. **Job Contract:** Draft a structured FinOps wire proposal (`recipient`, `amount_usd`, `purpose`, `risk_reason`), pause durably via `interrupt()` whenever `amount_usd > 10_000`, persist the checkpoint to SQLite, and resume later in a separate process with `Command(resume=...)`.
2. **What Can Go Wrong:**
   - **Non-idempotent code before `interrupt()`:** When a node resumes via `Command(resume=...)`, LangGraph re-executes the node *from its top* until `interrupt()` is reached (where it injects the resume payload instead of pausing). Any side effects (like charging a card or writing logs) placed *before* `interrupt()` inside the same node will run twice!
   - **Closing the connection too early / `MemorySaver` fallback:** Using `MemorySaver` loses all pending approvals on server restart or container redeploy.
   - **Stale or missing `thread_id`:** Resuming with the wrong `thread_id` silently starts an empty graph or resumes the wrong wire transfer.
3. **Success Criteria:**
   - Process 1 pauses at `human_approval`, emits `__interrupt__`, writes checkpoint state to `wire_approvals.sqlite3`, and exits with code `0`.
   - Process 2 (a brand-new Python interpreter) reads the pending interrupt from `app.get_state(config)`, resumes via `Command(resume=...)`, and routes to `execute_wire` (if approved) or `cancel_wire` (if rejected) without re-invoking the LLM draft node.

## What We Learned (Observed From Live Run)

- **True cross-process durability:** `PID 20048` drafted `$48,500.00` to `CloudScale Infra LLC`, persisted its `interrupt()` payload to `wire_approvals.sqlite3`, and exited; a separate process (`PID 8860`) loaded `next=('human_approval',)` and settled `WIRE-72062` without re-calling Gemini.
- **Rejection routing works symmetrically:** `wire-finops-002` paused in `PID 15392` and resumed with `approved=False` in `PID 17148`, routing cleanly to `cancel_wire` (`CANCELLED`).
- **Node replay semantics:** Because LangGraph replays the interrupted node from its top on `Command(resume=...)`, keeping `draft_wire` as an upstream node and placing zero side effects before `interrupt()` prevents duplicate LLM or DB calls.
- Multi-approver & edit-loop upgrade saved in [CHALLENGE.md](CHALLENGE.md).
