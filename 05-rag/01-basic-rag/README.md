# Phase 5.1 · Basic RAG (`01-basic-rag`)

A minimal, production-shaped **Retrieval-Augmented Generation** pipeline over local `.txt` documentation using **ChromaDB** and **Google Gemini** (`models/gemini-embedding-001` + `gemini-2.5-flash`).

## Files

- `docs/` — Fictional **PulseAPI** documentation (`authentication.txt`, `webhooks.txt`, `billing_and_refunds.txt`) so answers can be verified strictly against retrieved context rather than model pretraining.
- `ingest.py` — Offline indexing script: loads `.txt` files, chunks them with `RecursiveCharacterTextSplitter`, and upserts embeddings idempotently into `chroma_db/`.
- `main.py` — Online RAG query runner: retrieves top-$k$ chunks with L2 distance scores and prompts `gemini-2.5-flash` to answer strictly from context with citations.

## How to Run

1. Make sure `GEMINI_API_KEY` is set in `.env` and dependencies are installed (`pip install -r requirements.txt`).
2. Index the documents:
   ```bash
   python 05-rag/01-basic-rag/ingest.py
   ```
3. Run the retrieval & generation test suite:
   ```bash
   python 05-rag/01-basic-rag/main.py
   ```

## Senior Engineer Contract

1. **Job Contract:** Given a folder of `.txt` documents and a user question, retrieve the top-$k$ most relevant chunks and return an answer strictly grounded in those chunks (with `[filename.txt]` citations), or explicitly state `"I don't have that information in the docs."`
2. **What Can Go Wrong:**
   - Chunks are too small (loses section context) or too large (dilutes similarity / wastes tokens).
   - Missing chunk overlap splits answers across boundaries.
   - Out-of-corpus queries still retrieve top-$k$ unrelated chunks and waste an LLM call (or trigger hallucination if system rules are weak).
3. **Success Criteria:**
   - Single-doc and cross-doc queries covered by `docs/` return accurate, cited answers.
   - Out-of-corpus queries refuse cleanly instead of guessing from parametric memory.

## What We Learned (Observed From Live Run)

- `webhooks.txt` split between heading `2. Retry Schedule` (`chunk_1`) and Attempts 4–5 (`chunk_2`), demonstrating why **context headers** matter when chunks get separated from headings.
- Test 2 (compound query) needed `webhooks.txt::chunk_0` at rank #3 (`dist=0.4520`), while Test 4 (out-of-corpus) retrieved unrelated chunks at `dist=0.3620` and still paid for an LLM call — motivating both confidence gating (see [CHALLENGE.md](CHALLENGE.md)) and **Agentic RAG** (`02-agentic-rag`).

