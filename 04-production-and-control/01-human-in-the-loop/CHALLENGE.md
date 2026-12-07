# Challenge 04-01 · Risk-Tiered Policy (`READ` / `WRITE` / `DESTRUCTIVE`) + Audit Log

> **Domain:** SRE / Ops Control · **Builds on:** [main.py](main.py)

## Why This Matters

Not every tool deserves an annoying prompt (`check_server_status`), and not every write is equally dangerous. Production guardrails use **risk tiers**, allow parameter editing on rejection, and record an immutable audit trail.

## Your Mission

1. Add a 3rd tool `scale_replicas(service: str, count: int)` and classify all tools in a `TOOL_RISK_POLICY` map:
   - `READ` (`check_server_status`): auto-execute
   - `WRITE` (`scale_replicas`): require approval only if `count > 5`, otherwise auto-execute with warning log
   - `DESTRUCTIVE` (`reboot_server`): always require approval + allow the operator to type `edit` to change `server_id` before running
2. Write every decision (`timestamp`, `tool_name`, `args`, `risk_tier`, `decision`) to `hitl_audit.jsonl`.
3. Verify safe reads auto-run, `scale_replicas(count=10)` triggers approval, and `hitl_audit.jsonl` captures every event.
