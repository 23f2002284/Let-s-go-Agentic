# Concept Card: T-03 · Memory — What Agents Remember and Forget

## 🧠 The One-Line Idea
Agents juggle three memories: **short-term** (current chat buffer), **long-term** (external DB/Chroma across sessions), and **parametric** (frozen knowledge baked into model weights).

## 🌍 Real-World Analogy
Think of a **doctor's visit**. What you said five minutes ago in today's exam room is **short-term memory** (conversation window). Your medical chart in the clinic's filing cabinet is **long-term memory** (database/vector store). What the doctor learned in medical school years ago is **parametric memory** (model weights — static until retrained).

## 🤔 Why Does This Matter in AI Agents?
Context windows are finite and expensive. Without deliberate memory management — sliding windows, rolling summarization, vector fact stores, and episodic lessons — agents either hit token limits or suffer goldfish amnesia every time a session restarts.

## 👀 What It Looks Like in Code (10 lines max)
```python
# Short-term: recent turns + compressed summary
if len(messages) > 6:
    summary = summarize(messages[:-4])
    messages = messages[-4:]
# Long-term: recall user-scoped facts from ChromaDB
facts = memory_db.similarity_search(query, k=4, filter={"user_id": uid})
prompt = f"Summary: {summary}\nUser facts: {facts}\nQ: {query}"
```

## ❓ The Question to Ask Yourself After
*Which type of memory lets an agent remember your preferred language across separate days — and why must you filter it by `user_id`?*

## 🔗 Next Concept to Read
`T-04: Router Agents — The Traffic Controller` ([T-04-router-agents.md](T-04-router-agents.md))
