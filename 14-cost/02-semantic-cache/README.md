# Phase 6.4.2 · Semantic Cache (`02-semantic-cache`)

Caches LLM responses in ChromaDB keyed by query embedding, serving paraphrased repeat questions at `$0` LLM cost when cosine/L2 distance is below `MAX_CACHE_DISTANCE=0.16`, while rejecting distinct questions (like `429` vs `401`) so wrong answers are never served.

## How to Run

```bash
python 14-cost/02-semantic-cache/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Cache `(query, answer)` pairs in ChromaDB, serve semantic hits within `MAX_CACHE_DISTANCE` without calling Gemini, and miss cleanly on unrelated or subtly different queries.
2. **What Can Go Wrong:**
   - **False-positive cache hits:** Setting `max_distance` too loose causes `"HTTP 401"` to match cached `"HTTP 429"` answers!
   - **Tenant/time leaks:** Caching personalized or real-time queries without `user_id` scoping or TTL serves stale/private data across users.
3. **Success Criteria:**
   - Cold query misses, paraphrased repeat hits (`$0` LLM call, faster), and distinct HTTP status code (`401` vs `429`) misses cleanly.

## What We Learned (Observed From Live Run)

- `MAX_CACHE_DISTANCE=0.16` cleanly separated a paraphrase of HTTP 429 (`dist=0.0227`, **CACHE HIT** in `616.6ms` with `$0` LLM cost) from a distinct HTTP 401 query (`dist=0.2038`, **CACHE MISS**).
- Choosing the distance cutoff carefully prevents dangerous false-positive hits across similar-looking error codes (`429` vs `401`).
- Tenant-scoped cache + TTL challenge saved in [CHALLENGE.md](CHALLENGE.md).

