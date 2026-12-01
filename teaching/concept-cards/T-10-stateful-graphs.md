# Concept Card: T-10 · Stateful Graphs — Never Lose Your Place

## 🧠 The One-Line Idea
Stateful graphs model agent workflows as explicit typed states and transitions backed by checkpoints — enabling crash recovery, human pauses, and time-travel debugging.

## 🌍 Real-World Analogy
A **video game with save points**. If you lose to the final boss (or have to shut off the console for dinner), you respawn at the last save point with your exact inventory — instead of replaying Level 1 from scratch.

## 🤔 Why Does This Matter in AI Agents?
Long-running agents make dozens of API calls. Without persistent state checkpoints, a timeout on step 9 throws away 8 paid LLM calls — and debugging becomes guesswork. With `TypedDict` state + checkpointers, you can inspect, rewind, and replay any step deterministically.

## 👀 What It Looks Like in Code (10 lines max)
```python
graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tools_node)
graph.add_conditional_edges("agent", route, {"tools": "tools", END: END})
app = graph.compile(checkpointer=MemorySaver())
# Resume or inspect anytime by thread_id:
snapshot = app.get_state({"configurable": {"thread_id": "t1"}})
```

## ❓ The Question to Ask Yourself After
*Why is checkpointing essential for long-running or human-approval agents — and how does explicit `TypedDict` state prevent subtle bugs?*

## 🔗 Next Concept to Read
`T-11: RAG — Giving Agents a Searchable Memory` ([T-11-rag.md](T-11-rag.md))
