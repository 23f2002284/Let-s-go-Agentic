# Lesson 05-04 · Hybrid Search (BM25 + Dense Vector + RRF) & Parent-Child Chunks

> **Domain:** SRE Error-Code & Runbook Lookup · **Concepts:** `BM25Okapi`, ChromaDB Dense Retrieval, Reciprocal Rank Fusion (`RRF`), Parent-Child Chunk Expansion

Demonstrates why production RAG combines **lexical search (`BM25`)** with **dense embeddings** via **Reciprocal Rank Fusion (RRF)**, and indexes small **child chunks** for crisp retrieval while returning full **parent runbooks** to the LLM so mitigation commands are never cut in half.

## Files

- `main.py` — Builds a self-contained SRE runbook corpus (`ERR_PG_POOL_904`, `K8S_OOM_137`, `PULSE_429_BURST`, `TLS_HANDSHAKE_525`, `REDIS_MOVED_301`, `KAFKA_LAG_812`), indexes child chunks in both `BM25Okapi` and local `Chroma`, fuses rankings with RRF (`k=60`), expands winning child hits to parent runbooks, and answers 3 queries with `gemini-2.5-flash`.
- `CHALLENGE.md` — Unsolved follow-up benchmark comparing BM25 vs Dense vs RRF recall across exact error codes and semantic paraphrases.

## How to Run

```bash
python 05-rag/04-hybrid-bm25-rrf/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Retrieve high-precision matches across both exact error-code queries and semantic symptom paraphrases using BM25 + Dense + RRF, then expand child hits into full parent runbooks before grounding the LLM answer.
2. **What Can Go Wrong:**
   - **Tokenizer strips underscores/numbers:** Splitting only on whitespace or stripping `_` breaks exact error-code tokens like `ERR_PG_POOL_904`. Always tokenize with `r"[A-Za-z0-9_]+"`.
   - **Normalizing uncalibrated scores naively:** Adding raw BM25 scores (unbounded) directly to cosine/L2 distances fails without tuning; **RRF** fuses *ranks* (`1 / (k + rank)`), needing zero score calibration.
   - **Orphaned child fragments:** Sending only 180-char matched child snippets cuts off rollback commands; map `parent_id` back to the full parent runbook before generation.
3. **Success Criteria:**
   - Query 1 (`ERR_PG_POOL_904`) ranks the Postgres pool runbook `#1` via BM25+RRF even if dense embeddings rank semantically similar errors nearby.
   - Query 2 (memory spike paraphrase without `K8S_OOM_137`) ranks the OOMKill runbook `#1` via Dense+RRF.
   - Final Gemini answers include complete parent-runbook commands and cite `[runbook_id]`.

## What We Learned (Observed From Live Run)

- **RRF rescues single-retriever misses:** On Query 1 (`ERR_PG_POOL_904`), BM25 ranked a generic `"Root Cause"` chunk from `RB-KAFKA-812::c2` at `#1`, while Dense ranked `RB-PG-904::c0` `#1`. Fusing via RRF (`0.0325` vs `0.0164`) put `RB-PG-904::c0` cleanly on top.
- **Parent-Child expansion prevents truncated commands:** Matching 190-char child chunks returned the complete `[RB-K8S-137]` and `[RB-TLS-525]` mitigation commands (`kubectl` / `helm` / `openssl`) to Gemini without cutting off multi-line shell steps.
- **Multimodal content blocks in `langchain-google-genai>=4`:** `gemini-2.5-flash` responses can return a list of content blocks (`[{'type': 'text', ...}]`), so extracting text blocks explicitly keeps CLI output clean.
- Exact error-code recall benchmark saved in [CHALLENGE.md](CHALLENGE.md).
