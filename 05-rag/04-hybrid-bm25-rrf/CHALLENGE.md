# Challenge 05-04 · Exact Error-Code Recall Benchmark (BM25 vs Dense vs RRF)

> **Domain:** Error-Code & Runbook Lookup · **Builds on:** [main.py](main.py)

## Why This Matters

Claiming "hybrid search is better" isn't engineering — measuring `Recall@1` and `MRR` (Mean Reciprocal Rank) across a labeled evaluation set proves where BM25 wins, where Dense wins, and whether RRF weights (`bm25_weight` vs `dense_weight`) improve or hurt overall recall.

## Your Mission

1. **Build a 12-Query Labeled Benchmark Dataset:**
   - Add 4 more realistic runbooks (10 total) with subtle, overlapping error codes (e.g., `ERR_PG_POOL_904` vs `ERR_PG_LOCK_905` vs `ERR_PG_REPLICA_906`).
   - Write 12 test queries (`4` exact-code queries, `4` symptom-paraphrase queries, `4` mixed queries), each labeled with its ground-truth `expected_parent_id`.
2. **Evaluate `Recall@1`, `Recall@3`, and `MRR` Without LLM Calls:**
   - Run all 12 queries through `BM25-only`, `Dense-only`, and `Weighted RRF`.
   - Print a side-by-side comparison table across the 3 query buckets.
3. **Tune Weighted RRF + Cross-Encoder Gate:**
   - Experiment with `rrf_weights` (e.g. `1.5 * bm25_rrf + 1.0 * dense_rrf`) and assert `RRF Recall@1 >= max(BM25 Recall@1, Dense Recall@1)` across the full 12-query suite.
