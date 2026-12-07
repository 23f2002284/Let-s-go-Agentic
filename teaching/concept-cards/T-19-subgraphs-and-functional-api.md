# Concept Card: T-19 · Subgraphs & LangGraph Functional API (`@entrypoint` / `@task`)

## 🧠 The One-Line Idea
Compose complex systems either as **modular `StateGraph` subgraphs** (shared schema, private-schema airlock, or `checkpointer=True`) or with LangGraph's **Functional API** (`@entrypoint` + `@task`), which gives imperative Python loops crash-safe checkpointed replay.

## 🌍 Real-World Analogy
- **Subgraphs:** Specialized hospital departments—shared-schema departments write straight onto the main chart, while **private-schema** labs work inside a cleanroom and send only the final diagnosis back through an adapter window.
- **Functional API (`@entrypoint` + `@task`):** A **recipe with sealed prep-steps**. If the power goes out before Step 3 (`interrupt()` or crash), when you re-read the recipe (`@entrypoint`), Steps 1 & 2 (`@task`s) are already sealed in Tupperware in the fridge (`SqliteSaver`), so you grab their saved results and continue straight to Step 3!

## 🤔 Why Does This Matter in AI Agents?
1. **Keep parent state clean:** Private-schema subgraphs prevent intermediate scratchpads and raw clauses from bloating top-level state.
2. **Imperative code without graph boilerplate:** When workflow logic is mostly sequential loops + `if/else` + `interrupt()`, `@entrypoint` + `@task` gives full LangGraph persistence (`SqliteSaver`, `interrupt()`, `previous` state) in plain Python functions.
3. **Side-effect safety on replay:** `@task` outputs are memoized per checkpointed step—never re-run on resume—while unwrapped code inside `@entrypoint` replays on every resume.

## 👀 What It Looks Like in Code (10 lines max)
```python
@task
def call_paid_api(payload: dict) -> dict:
    return api.post(payload)  # Checkpointed! Never re-runs on resume.

@entrypoint(checkpointer=saver)
def workflow(data: dict, *, previous: dict | None = None):
    res = call_paid_api(data).result()
    approved = interrupt({"review": res})  # On resume, call_paid_api returns cached res!
    return entrypoint.final(value=res, save={"last": res})
```

## ❓ The Question to Ask Yourself After
*When should you isolate a subgraph with a private schema + adapter instead of sharing `AgentState` — and why must external API calls inside `@entrypoint` always be wrapped in `@task`?*

## 🔗 Next Concept to Read
`T-20: DeepAgents Harness — write_todos, Backends & Eviction` ([T-20-deep-agents-harness.md](T-20-deep-agents-harness.md))
