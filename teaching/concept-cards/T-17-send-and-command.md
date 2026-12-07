# Concept Card: T-17 · Dynamic Fan-Out (`Send`) & `Command` Routing

## 🧠 The One-Line Idea
Use **`Send(node, payload)`** when you need $N$ parallel workers whose count is only known at runtime, and **`Command(goto=..., update=...)`** when a node needs to mutate state and pick its next target (or jump out of a subgraph via `Command.PARENT`) in one atomic return.

## 🌍 Real-World Analogy
- **`Send(...)` (Pop-Up Inspection Booths):** When a cargo ship unloads an unknown number of containers ($N$), the dock master opens $N$ parallel inspection booths at once—each booth inspects one container (`Send`) and drops its report into a shared clipboard (`operator.add` reducer).
- **`Command(...)` (Hospital Direct Transfer + Red Phone):** Instead of filling out a discharge form and walking back to a central triage router (`add_conditional_edges`), a specialist updates the chart AND transfers you directly to Cardiology (`Command(goto="cardiology", update=...)`)—or hits the red phone inside an isolated clinic (`Command(graph=Command.PARENT, goto="er")`) to escalate straight to the main hospital!

## 🤔 Why Does This Matter in AI Agents?
1. **Runtime-sized parallelism (`Send`):** Multi-file auditors, batch researchers, and map-reduce pipelines don't know $N$ when the graph is compiled.
2. **Cleaner multi-agent hand-offs (`Command`):** Agents update state and hand off control without maintaining separate redundant `add_conditional_edges` routing tables.
3. **Cross-graph escalation (`Command.PARENT`):** Nested subgraphs can escalate directly to parent supervisor/HITL nodes—just don't attach an unconditional `add_edge` out of the same subgraph, and include any needed updates inside `Command.update`.

## 👀 What It Looks Like in Code (10 lines max)
```python
# 1. Dynamic N-way Map-Reduce via Send + reducer:
def fan_out(state):
    return [Send("audit_file", {"path": p}) for p in state["files"]]

# 2. Subgraph node jumping straight to parent 'escalate_ops':
def inspect_customs(state) -> Command[Literal["release"]]:
    if not state["cleared"]:
        return Command(graph=Command.PARENT, goto="escalate_ops", update={"status": "HOLD"})
    return Command(goto="release", update={"status": "CLEARED"})
```

## ❓ The Question to Ask Yourself After
*When should you use `Send(...)` vs `Command(goto=...)`, and what happens if you attach a static `add_edge(subgraph, next_node)` when the subgraph also uses `Command(graph=Command.PARENT, goto="escalate")`?*

## 🔗 Next Concept to Read
`T-18: Durable HITL & Sagas` ([T-18-durable-hitl-and-sagas.md](T-18-durable-hitl-and-sagas.md)) or `T-19: Subgraphs & Functional API` ([T-19-subgraphs-and-functional-api.md](T-19-subgraphs-and-functional-api.md))
