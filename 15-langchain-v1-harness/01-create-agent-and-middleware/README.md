# Lesson 15-01 · `create_agent` & Core Middleware (`@dynamic_prompt`, `@wrap_model_call`, `@wrap_tool_call`)

> **Domain:** SRE Incident Triage · **Concepts:** LangChain v1+ `create_agent`, Onion Middleware Stack, `@dynamic_prompt`, `@wrap_model_call`, `@wrap_tool_call`

Introduces LangChain v1+'s unified agent harness `create_agent(...)` and custom middleware decorators. Instead of scattering prompt formatting, retry/error handling, policy checks, and telemetry inside bespoke ReAct `while` loops, middleware wraps model and tool calls cleanly like an **onion** around the core loop.

## Files

- `main.py` — Builds a single SRE Incident Triage agent using `create_agent(..., context_schema=IncidentContext, middleware=[...])` and runs two triage scenarios (`staging / SEV-3` vs `prod / SEV-1`) using `@dynamic_prompt`, `@wrap_model_call`, and `@wrap_tool_call`.
- `CHALLENGE.md` — Unsolved follow-up challenge for role-based dynamic prompts + per-tool latency telemetry middleware.

## How to Run

```bash
python 15-langchain-v1-harness/01-create-agent-and-middleware/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Compose one `create_agent` instance whose behavior adapts per invocation via `IncidentContext`, while intercepting every model call (`@wrap_model_call`) and tool call (`@wrap_tool_call`) for latency logging and environment policy enforcement.
2. **What Can Go Wrong:**
   - **Mutating global prompts per request:** Rebuilding agents or mutating shared prompt globals causes race conditions under concurrent requests; `@dynamic_prompt` derives the system prompt cleanly from `request.runtime.context`.
   - **Unhandled tool exceptions crashing the loop:** Without a `@wrap_tool_call` error boundary returning a `ToolMessage`, a transient tool exception aborts the entire agent run instead of letting the LLM adapt.
   - **Wrong middleware ordering:** Remember middleware executes outer-to-inner on request and inner-to-outer on response — place observability/policy hooks before downstream modifiers.
3. **Success Criteria:**
   - Scenario 1 (`staging / SEV-3`) inspects `checkout-api` without paging on-call, guided by the dynamic staging prompt.
   - Scenario 2 (`prod / SEV-1`) checks health + logs and pages `sre-primary` when DB pool exhaustion is confirmed, with `@wrap_model_call` and `@wrap_tool_call` printing per-call latencies.

## What We Learned (Observed From Live Run)

- **One compiled agent, two distinct behaviors via `context=`:** Passing `IncidentContext(environment="staging", severity="SEV-3")` vs `("prod", "SEV-1")` dynamically swapped the system prompt in `@dynamic_prompt` without rebuilding the graph.
- **Zero-boilerplate onion telemetry:** `@wrap_model_call` logged LLM round-trips (`475ms–1281ms`) and emitted tool calls, while `@wrap_tool_call` timed every tool execution (`0.59ms–7.56ms`) and guarded `page_oncall_engineer` against non-prod calls.
- Role-based prompt & stateful telemetry middleware challenge saved in [CHALLENGE.md](CHALLENGE.md).
