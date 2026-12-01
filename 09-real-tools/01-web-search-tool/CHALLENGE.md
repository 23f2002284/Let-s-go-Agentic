# Challenge 5.14: Multi-Engine Search Fallback & Domain Filter

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Add an optional `allowed_domain: str | None = None` parameter to `search_web` (validated against injection characters!).
2. Add a simple in-memory **TTL cache** (`300s`) keyed by `(query, allowed_domain)` so identical searches inside one agent session don't burn duplicate API quota.
3. Write a `pytest` unit test mocking `httpx.Client` to simulate a `429` followed by `200 OK`, verifying the retry succeeds!
