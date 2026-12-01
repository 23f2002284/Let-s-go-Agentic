# Phase 5.1.2 · Agentic RAG (`02-agentic-rag`)

An **Agentic RAG** implementation built as a bounded **LangGraph `StateGraph`**. Instead of retrieving unconditionally on every prompt, the agent decides *when* to call `search_pulseapi_docs`, decomposes compound questions into focused sub-queries, and stops safely within a `MAX_SEARCH_STEPS` budget.

## How to Run

1. Make sure `01-basic-rag` has already indexed `docs/` into `chroma_db/`:
   ```bash
   python 05-rag/01-basic-rag/ingest.py
   ```
2. Run the Agentic RAG tests:
   ```bash
   python 05-rag/02-agentic-rag/main.py
   ```

## Senior Engineer Contract

1. **Job Contract:** Given any user prompt, decide whether to answer directly from general knowledge or invoke `search_pulseapi_docs` (using focused sub-queries when needed, up to `MAX_SEARCH_STEPS`), then synthesize a cited answer or report that the docs do not cover the topic.
2. **What Can Go Wrong:**
   - **Over-confidence:** Agent answers a PulseAPI-specific question from pretraining without calling the search tool.
   - **Unbounded loop:** Agent keeps rewriting queries forever when a topic is missing from the docs.
   - **Tool misuse:** Agent passes an empty or overly long query to the vector search tool.
3. **Success Criteria:**
   - General programming/CS questions trigger **0 tool calls** and answer directly.
   - Compound PulseAPI questions trigger focused sub-queries and cite each source file accurately.
   - Out-of-corpus PulseAPI questions search, observe missing info, stay within `MAX_SEARCH_STEPS`, and report the gap honestly.

## What We Learned (Observed From Live Run)

- **Test 1 (General CS):** `0` search rounds, `0` tool calls — the agent skipped ChromaDB completely and answered directly.
- **Test 2 (Compound Query):** `1` round, `2` parallel tool calls (`'key rotation grace period'` and `'webhook delivery timeout'`) — decomposing the question solved the rank-#3 distance drift we saw in `01-basic-rag`.
- **Test 3 (Out-of-Corpus):** `1` round, `2` tool calls (`'GraphQL subscriptions'`, `'OAuth2 PKCE'`) — cleanly reported the docs don't cover either feature without hitting `MAX_SEARCH_STEPS`.
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

