# Concept Card: T-18 · Durable HITL (`SqliteSaver` + `interrupt()`) & Sagas

## 🧠 The One-Line Idea
Production agents survive crashes, long human waits, and network retries by combining **SQLite/DB-backed `interrupt()` checkpoints** with **deterministic `idempotency_key` ledgers** and **reverse Saga rollbacks**.

## 🌍 Real-World Analogy
Think of a **notarized escrow closing**: if the buyer takes three days to sign (`interrupt()`), the escrow folder sits safely in a vault (`SqliteSaver`) rather than on a clerk's desk (`MemorySaver`). And if the title transfer fails at the final step, escrow unwinds in reverse (refund wire, release deed) using receipt numbers so nothing is double-charged (`idempotency_key` + Saga).

## 🤔 Why Does This Matter in AI Agents?
1. **`input()` + `MemorySaver` fail in production:** Web servers restart and humans take hours to approve a wire or deploy. `SqliteSaver` + `interrupt()` + `Command(resume=...)` pause cleanly across OS process boundaries.
2. **Nodes replay from line 1 on resume:** Put zero side effects *before* `interrupt()`, or they execute twice.
3. **Retries happen:** Without deterministic `idempotency_key`s (`order_id:step:hash`) and LIFO compensating rollbacks, flaky APIs cause double charges and half-broken state.

## 👀 What It Looks Like in Code (10 lines max)
```python
def approve_wire(state):
    decision = interrupt({"amount": state["amount_usd"], "to": state["recipient"]})
    return {"approved": decision["approved"]}

with SqliteSaver.from_conn_string("approvals.sqlite3") as saver:
    app = workflow.compile(checkpointer=saver)
    paused = app.invoke(inputs, config={"configurable": {"thread_id": "t1"}})
    # Later, in a brand-new Python process:
    done = app.invoke(Command(resume={"approved": True}), config={"configurable": {"thread_id": "t1"}})
```

## ❓ The Question to Ask Yourself After
*Why do side effects placed BEFORE `interrupt()` inside a LangGraph node run twice on resume — and why must `idempotency_key`s never use `uuid4()` inside a retry loop?*

## 🔗 Next Concept to Read
`T-19: Subgraphs & Functional API` ([T-19-subgraphs-and-functional-api.md](T-19-subgraphs-and-functional-api.md))
