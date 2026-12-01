# Concept Card: T-09 · Human-in-the-Loop (When to Ask Permission)

## 🧠 The One-Line Idea
High-impact or irreversible agent actions pause at an explicit checkpoint so a human can inspect, edit, approve, or reject the action before execution.

## 🌍 Real-World Analogy
Giving a **junior finance intern** power to *draft* wire transfers, while requiring a **VP's signature** before money leaves the bank. Reading balances can be autonomous; moving money or deleting production data always hits a human gate.

## 🤔 Why Does This Matter in AI Agents?
Even 99% accurate agents make 1% catastrophic mistakes — and prompt injections can try to trick them on purpose. Pairing **Minimal Autonomy** with a Human-in-the-Loop interrupt ensures the agent does 95% of the prep work safely while humans stay accountable for irreversible side effects.

## 👀 What It Looks Like in Code (10 lines max)
```python
# Pause graph execution right before the sensitive 'execute_action' node
app = graph.compile(
    checkpointer=MemorySaver(),
    interrupt_before=["execute_sensitive_tool"],
)
state = app.invoke(inputs, config=thread)
if input(f"Approve {state['pending_action']}? (y/n): ") == "y":
    app.invoke(None, config=thread)  # Resume from exact checkpoint!
```

## ❓ The Question to Ask Yourself After
*List 5 agent actions that should ALWAYS require human approval — and 3 read-only actions that shouldn't.*

## 🔗 Next Concept to Read
`T-10: Stateful Graphs — Never Lose Your Place` ([T-10-stateful-graphs.md](T-10-stateful-graphs.md))
