# Concept Card: T-15 · LangChain v1+ Middleware & `ToolRuntime`

## 🧠 The One-Line Idea
LangChain v1+'s `create_agent` wraps every model and tool call in composable **middleware layers** (`@dynamic_prompt`, `@wrap_model_call`, `@wrap_tool_call`, `PIIMiddleware`, `ToolRetryMiddleware`) while injecting trusted server identity and graph state into tools via `ToolRuntime` — completely hidden from the LLM's JSON schema.

## 🌍 Real-World Analogy
Think of a **hospital keycard badge + pneumatic tube**:
- **Middleware** is the security & compliance desk around every room — stripping patient SSNs (`PIIMiddleware`), retrying a busy pharmacy printer (`ToolRetryMiddleware`), and handing doctors vs interns different checklists (`@dynamic_prompt`).
- **`ToolRuntime`** is the **badge reader** on the wall: the doctor never types their own employee ID or clearance level into a form (`args_schema`); the system reads it from their authenticated badge (`runtime.context`) and updates the patient chart (`Command(update=...)`).

## 🤔 Why Does This Matter in AI Agents?
1. **Separation of concerns:** Prompt logic, PII scrubbing, retries, call caps, and telemetry live in reusable middleware instead of tangled `while` loops.
2. **Structural tenant security:** Putting `tenant_id` or `role` in `context_schema` + `runtime: ToolRuntime` strips them from `tool_call_schema`, making cross-tenant prompt-injection forgery impossible at the tool boundary.
3. **Tools as first-class state updaters:** Returning `Command(update={..., "messages": [ToolMessage(...)]})` lets tools mutate typed `AgentState` fields directly (using reducers like `operator.add` when tools run in parallel).

## 👀 What It Looks Like in Code (10 lines max)
```python
@tool
def switch_project(slug: str, runtime: ToolRuntime[WorkspaceCtx, WorkspaceState]) -> Command:
    if slug not in TENANTS[runtime.context.tenant_id]:
        return Command(update={"messages": [ToolMessage("Denied", tool_call_id=runtime.tool_call_id)]})
    return Command(update={"active_project": slug,
                           "messages": [ToolMessage(f"Active={slug}", tool_call_id=runtime.tool_call_id)]})

agent = create_agent(model=llm, tools=[switch_project],
                     middleware=[PIIMiddleware("email"), ToolRetryMiddleware(max_retries=2)],
                     state_schema=WorkspaceState, context_schema=WorkspaceCtx)
```

## ❓ The Question to Ask Yourself After
*Why is passing `tenant_id` and `role` through `context_schema` + `ToolRuntime` fundamentally safer than making them parameters on a `@tool` function — and why must state lists updated by parallel `Command`-returning tools use `Annotated[list[str], operator.add]`?*

## 🔗 Next Concept to Read
`T-16: Context Engineering — Compaction, Eviction & KV Caching` ([T-16-context-engineering.md](T-16-context-engineering.md))
