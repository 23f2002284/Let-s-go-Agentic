# Phase 6.3.1 · Agent Message Passing via `asyncio.Queue` (`01-message-passing`)

Two independent async agents (`creator_agent` and `reviewer_agent`) communicate exclusively via typed immutable `AgentMessage` envelopes over `asyncio.Queue` channels with correlation IDs and graceful `SHUTDOWN` handling.

## How to Run

```bash
python 13-protocols/01-message-passing/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Decouple two concurrent agents so all coordination flows through typed `AgentMessage` envelopes (`msg_id`, `correlation_id`, `sender`, `recipient`, `kind`, `payload`) on `asyncio.Queue`s.
2. **What Can Go Wrong:**
   - **Deadlocks:** Both agents waiting on `inbox.get()` forever without an explicit `SHUTDOWN` sentinel or bounded `max_rounds`.
   - **Mixed conversations:** Missing `correlation_id` causes replies from task A to collide with task B.
3. **Success Criteria:**
   - Creator sends v1 → Reviewer sends 1 critique → Creator revises → Reviewer approves → clean shutdown with zero hangs.

## What We Learned (Observed From Live Run)

- Both coroutines coordinated strictly over `asyncio.Queue` with `correlation_id` matching (`corr=4d55e69d`), completing a full `REQUEST -> CRITIQUE -> REQUEST -> APPROVED -> SHUTDOWN` cycle with zero shared globals.
- Queuing challenge saved in [CHALLENGE.md](CHALLENGE.md).

