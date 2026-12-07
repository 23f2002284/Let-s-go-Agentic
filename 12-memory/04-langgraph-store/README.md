# Lesson 12-04 · Native LangGraph `BaseStore` (`InMemoryStore`) Cross-Thread Memory

> **Domain:** Adaptive Coding / Study Mentor · **Concepts:** `InMemoryStore`, `BaseStore` Dependency Injection, Hierarchical Namespaces, Semantic Vector Search Across Threads

Demonstrates why **checkpointers (`thread_id`)** and **stores (`BaseStore`)** solve two different memory problems in LangGraph:
- **`MemorySaver` (checkpointer)** persists message history *within one conversation thread* (`thread_id="session-mon"`).
- **`InMemoryStore` (`BaseStore`)** persists structured profile preferences and semantic mistake notes *across all threads* under hierarchical namespaces (`("mentors", user_id, "profile")` and `("mentors", user_id, "mistakes")`).

## Files

- `main.py` — Runs an Adaptive Study Mentor graph compiled with both `MemorySaver()` and `InMemoryStore(index=...)` (Gemini `3072`-dim embeddings). Thread 1 (`session-mon`) captures learner preferences and a struggle topic; Thread 2 (`session-fri`, a brand-new `thread_id`) semantically retrieves those memories to personalize its explanation.
- `CHALLENGE.md` — Unsolved follow-up challenge on multi-user namespace isolation and preference overwrites/updates across threads.

## How to Run

```bash
python 12-memory/04-langgraph-store/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Persist user preferences and learning mistakes into `BaseStore` namespaces scoped by `user_id`, and retrieve them via both exact key lookup (`store.get`) and semantic vector search (`store.search`) in a completely separate `thread_id`.
2. **What Can Go Wrong:**
   - **Confusing checkpointer with store:** Storing long-term user traits only in graph state (`messages`) loses them whenever a user opens a fresh chat thread.
   - **Dimension mismatch in `index={"dims": ...}`:** Setting `dims=768` for `models/gemini-embedding-001` (which emits `3072`-dim vectors) fails on vector insertion/search.
   - **Unscoped namespaces:** Putting all users under `("memories",)` leaks User A's notes into User B's sessions; always include `user_id` in the namespace tuple.
3. **Success Criteria:**
   - Thread 1 extracts and writes both `profile` (`Rust-to-Python analogies`) and `mistakes` (`asyncio.gather` vs `asyncio.wait`) into `InMemoryStore`.
   - Thread 2 (`session-fri`) has zero prior messages in its checkpointer yet recalls both facts via `store.get` + `store.search` and adapts its response accordingly.

## What We Learned (Observed From Live Run)

- **Clean separation between thread state and cross-thread memory:** Before Thread 2 (`session-fri`) started, `app.get_state(thread_2).values.get("messages", [])` was `0`, yet `BaseStore` injected both `Profile memory: Rust-to-Python analogies` and semantic hit `[asyncio] Mixing up asyncio.gather vs asyncio.wait... (score=0.751)`.
- **Automatic dependency injection:** Passing `store=store` to `graph.compile(...)` automatically populates `*, store: BaseStore` in every node without polluting `MentorState`.
- **Exact embedding dims matter:** `models/gemini-embedding-001` emits `3072`-dim vectors, which must match `InMemoryStore(index={"dims": 3072, ...})`.
- Multi-user isolation & preference update challenge saved in [CHALLENGE.md](CHALLENGE.md).
