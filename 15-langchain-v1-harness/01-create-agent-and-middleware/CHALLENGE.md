# Challenge 15-01 · Role-Based Dynamic Prompt + Per-Tool Latency Telemetry Middleware

> **Domain:** SRE Incident Triage · **Builds on:** [main.py](main.py)

## Why This Matters

In production multi-user agent platforms, **interns**, **on-call SREs**, and **incident commanders** call the exact same agent endpoint — but each role needs tailored guidance, restricted tool permissions, and structured per-tool SLA telemetry (`p50` / `max` latency + error counts).

## Your Mission

1. **Extend `IncidentContext` with `caller_role: Literal["intern", "sre", "commander"]`:**
   - Update `@dynamic_prompt` so `"intern"` gets step-by-step explanations and read-only instructions, while `"commander"` gets terse executive bullet points.
2. **Enforce Role Permissions Inside `@wrap_tool_call`:**
   - Block `page_oncall_engineer` whenever `caller_role == "intern"` (returning a clear `ToolMessage` permission error), regardless of `environment`.
3. **Class-Based Telemetry Middleware (`AgentMiddleware`):**
   - Build a stateful `TelemetryMiddleware(AgentMiddleware)` (or accumulator passed via context/callback) that records `{tool_name, duration_ms, ok}` for every tool call and prints a summary table at the end of a 3-scenario run (`intern`, `sre`, `commander`).
