# Challenge 6.10: Tenant-Scoped Semantic Cache + TTL Eviction

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Never share semantic cache entries across different users or changing documents!
2. Add `user_id` + `created_at` metadata to `SemanticCache.put()` and enforce **both** `filter={"user_id": user_id}` and a `ttl_seconds=3600` expiration check in `SemanticCache.lookup()`.
3. Prove with a test that User B never gets User A's cached personal answer and expired entries trigger a fresh LLM call!
