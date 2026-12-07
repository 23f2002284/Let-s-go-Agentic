# Lesson 15-03 · `ToolRuntime` Dependency Injection & Tools Returning `Command(update=...)`

> **Domain:** Multi-Tenant SaaS Workspace Ops · **Concepts:** `context_schema`, `ToolRuntime`, `_DirectlyInjectedToolArg`, `AgentState` Subclasses, Tools Returning `Command(update=...)`

Demonstrates how LangChain v1+ tools receive trusted server-side context (`tenant_id`, `role`, `actor_email`) and live graph `state` via `runtime: ToolRuntime` **without exposing those auth parameters in the LLM's JSON tool schema**, and how tools directly mutate custom `AgentState` fields by returning `Command(update=...)`.

## Files

- `main.py` — Inspects generated tool schemas to prove `runtime` is hidden from Gemini, then runs two isolated SaaS tenant sessions (`acme-corp` as `viewer` vs `globex-io` as `admin`) using `ToolRuntime` and `Command(update=...)`.
- `CHALLENGE.md` — Unsolved follow-up challenge for building tenant-scoped billing/role tools with zero auth arg exposure.

## How to Run

```bash
python 15-langchain-v1-harness/03-tool-runtime-and-commands/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Inject `tenant_id`, `actor_email`, and `role` solely via `context_schema=WorkspaceContext` + `runtime: ToolRuntime`, enforce tenant isolation and RBAC inside Python tool code, and update custom state fields (`active_project`, `plan_tier`, `applied_changes`) via `Command(update=...)`.
2. **What Can Go Wrong:**
   - **Passing `tenant_id` or `role` as normal tool arguments:** Prompt injections can trivially forge `tenant_id="other-corp"` or `role="admin"` if the LLM controls those fields.
   - **Forgetting `ToolMessage(..., tool_call_id=runtime.tool_call_id)` inside `Command(update={"messages": [...]})`:** LangGraph requires a matching `ToolMessage` for every `tool_call_id` in the preceding `AIMessage`, or the next model turn crashes with an unmatched tool call error.
   - **Expecting `ToolRuntime` to appear in schema:** Only `project_slug` / `new_tier` appear in `args_schema`; `runtime` is stripped automatically.
3. **Success Criteria:**
   - Printed JSON schemas confirm `tenant_id`, `role`, and `runtime` are absent from LLM-visible tool parameters.
   - `acme-corp` (`viewer`) switches `active_project` to `"atlas-web"` via `Command(update=...)` and is blocked from upgrading plan tier.
   - `globex-io` (`admin`) never sees `acme-corp` projects and updates `plan_tier="enterprise"` + `applied_changes` in final graph state.

## What We Learned (Observed From Live Run)

- **Zero auth exposure in LLM tool schemas:** Inspecting `tool.tool_call_schema.model_json_schema()` confirmed `list_workspace_projects` exposed `args=[]`, while `switch_active_project` exposed only `['project_slug']` — `runtime` (`tenant_id`, `role`, `actor_email`) never reached Gemini.
- **Concurrent tool `Command(update=...)` requires reducers:** Because Gemini invoked `switch_active_project` and `upgrade_tenant_plan` in parallel in the same superstep, `applied_changes` initially raised `InvalidUpdateError` until annotated with `Annotated[list[str], operator.add]`, which merged both into `['switched_project:nebula-ml', 'upgraded_tier:enterprise']`.
- Tenant-scoped billing & prompt-injection proof saved in [CHALLENGE.md](CHALLENGE.md).
