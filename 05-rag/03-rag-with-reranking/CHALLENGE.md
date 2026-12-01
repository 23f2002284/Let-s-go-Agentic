# Challenge 5.3: Hybrid Search + Reranker Score Gate

> Saved for later — complete after finishing the core modules!

## Why This Matters

Dense vector search can miss exact identifiers (like `X-Pulse-Signature`, `PULSE_429`, or `whsec_`), while cross-encoder rerankers give raw logit scores that can still be negative on out-of-corpus queries.

## Your Mission (2 Upgrades)

1. **Cross-Encoder Confidence Gate ([main.py](main.py)):**
   Inspect the `ce=` logit score for an out-of-corpus query (e.g., `"Does PulseAPI support GraphQL subscriptions?"`). Add a `min_rerank_score` threshold so if even rank `#1` falls below the threshold, you skip the LLM call and return `"I don't have that information in the docs."`
2. **Hybrid Stage 1 (Keyword + Vector):**
   Add simple BM25 or keyword overlap scoring alongside ChromaDB in Stage 1 (Reciprocal Rank Fusion over `N=8` vector hits + keyword hits), then feed the merged unique candidates into `CrossEncoder`! Test with an exact-identifier query like `"whsec_"` or `"X-Pulse-Key"`.
