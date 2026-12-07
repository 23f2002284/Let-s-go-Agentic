# Quest 9 · Human-in-the-Loop (`01-human-in-the-loop`)

Demonstrates a safety approval gate before executing destructive tools: `check_server_status` runs automatically, while `reboot_server` pauses for explicit human confirmation (`y/n`) and feeds any denial back to the LLM as a `ToolMessage`.

## Files

- `main.py` — Runs safe vs destructive DevOps scenarios using an interactive `input()` approval check.

## How to Run

```bash
python 04-production-and-control/01-human-in-the-loop/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Intercept sensitive or irreversible tool calls before execution and inject human approval or denial back into the agent loop.
2. **What Can Go Wrong:**
   - Blocking `input()` cannot survive process restarts or serve web/API webhooks (upgraded to `interrupt()` + `SqliteSaver` in `04-03-durable-hitl-sqlite`).
   - Binary `approve/deny` lacks risk tiers or audit logs.
3. **Success Criteria:**
   - Safe read tools run uninterrupted; denied destructive tools never execute and are cleanly explained to the user.
