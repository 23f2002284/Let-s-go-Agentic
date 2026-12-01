# Phase 6.2.2 · Vector Long-Term Memory (`02-vector-long-term`)

Extracts durable facts from conversations via Pydantic `ExtractedFacts`, persists them per `user_id` inside ChromaDB (`chroma_db/`), and recalls only semantically relevant user facts in future sessions using metadata filtering (`filter={"user_id": user_id}`).

## How to Run

```bash
python 12-memory/02-vector-long-term/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Extract durable facts from Session 1, store them idempotently in ChromaDB scoped by `user_id`, and retrieve relevant memories in Session 2 to personalize the response.
2. **What Can Go Wrong:**
   - **Cross-user memory leak:** Searching ChromaDB without `filter={"user_id": ...}` leaks User A's preferences to User B.
   - **Duplicate vector clutter:** Re-running extraction without content-hashed IDs bloats the vector store.
3. **Success Criteria:**
   - Session 2 recalls `ws_dev_12` and `LangGraph`/`Gemini` without seeing Session 1's transcript.

## What We Learned (Observed From Live Run)

- **Top-$k$ size matters even on small memories:** With 4 stored facts, `k=3` initially missed the tech-stack fact at rank #4 because `"concise"` and `"name"` scored closer; raising retrieval to `k=5` restored full recall (`Python, LangGraph, Gemini` + `ws_dev_12`).
- Upgraded `opentelemetry-sdk` to match `opentelemetry-api==1.45.3` so `chromadb` telemetry imports cleanly.
- Cross-session CLI challenge saved in [CHALLENGE.md](CHALLENGE.md).

