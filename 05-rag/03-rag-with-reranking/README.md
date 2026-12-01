# Phase 5.1.3 · RAG with Reranking (`03-rag-with-reranking`)

Two-stage retrieval combining fast **bi-encoder vector recall** (ChromaDB top-$N=8$) with accurate **cross-encoder reranking** (`cross-encoder/ms-marco-MiniLM-L-6-v2` keeping top-$K=2$) before sending context to `gemini-2.5-flash`.

## How to Run

1. Ensure `01-basic-rag` has already populated `chroma_db/`:
   ```bash
   python 05-rag/01-basic-rag/ingest.py
   ```
2. Run the reranking comparison suite:
   ```bash
   python 05-rag/03-rag-with-reranking/main.py
   ```

## Senior Engineer Contract

1. **Job Contract:** Retrieve a broad candidate pool ($N=8$) via ChromaDB, score every `(query, chunk)` pair jointly with a `CrossEncoder`, and pass only the top-$K=2$ reranked chunks to Gemini for a grounded, cited answer.
2. **What Can Go Wrong:**
   - **Stage 1 recall too small:** If $N$ is too narrow and the true chunk misses the top-$N$, the reranker can never promote it.
   - **Latency blowup:** Running a cross-encoder over an entire database instead of a small candidate pool ($N \approx 8\text{–}20$) slows queries down dramatically.
   - **Out-of-corpus hallucinations:** Even after reranking, all cross-encoder logits can be negative when no chunk answers the query.
3. **Success Criteria:**
   - Output displays Stage 1 (bi-encoder rank & L2 distance) alongside Stage 2 (cross-encoder score & new rank), clearly showing relevant chunks promoted into top-$K$.
   - Final answers cite the promoted source files accurately.

## What We Learned (Observed From Live Run)

- **Promotions happened on paraphrases:** In Test 3 (*"Can I get my money back on a monthly subscription?"*), `billing_and_refunds.txt::chunk_1` (`$29/month` pricing) rose from `#3 -> #2` (`shift +1`) above `chunk_0` (`Billing Cycle`).
- **Clear separation on exact intent:** In Test 1 and Test 2, the winning chunk scored `+4.113` and `+4.028`, while runner-up chunks dropped to `-5.155` or `-10.8+`.
- **MS-MARCO logits aren't calibrated 0–1 probabilities:** In Test 3, even the true winning chunk scored `-7.771` because `"money back"` paraphrased `"non-refundable"` — proving why a naive `ce > 0` threshold would falsely drop valid answers.
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

