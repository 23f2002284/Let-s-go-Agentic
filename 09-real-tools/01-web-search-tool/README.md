# Phase 5.5.1 · Real Web Search Tool (`01-web-search-tool`)

Production-shaped wrapper around a live HTTP search API (`Tavily` when `TAVILY_API_KEY` is configured, falling back to the live `Wikipedia Search API` via `httpx`), demonstrating strict input validation, timeouts, `429`/`5xx` retries, and clean markdown formatting for LLM consumption.

## How to Run

```bash
python 09-real-tools/01-web-search-tool/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Validate query length (`1..300` chars), call a real external search API with an explicit timeout and `User-Agent`, retry transient `429`/`5xx` errors, and return clean markdown results (`title`, `url`, `snippet`) to the agent.
2. **What Can Go Wrong:**
   - **No timeout:** A hung HTTP call freezes the entire agent turn indefinitely.
   - **Dumping raw JSON into context:** Passing 20KB of raw API JSON wastes tokens and confuses the LLM; format only top-3 titles, URLs, and clean snippets.
   - **Missing `User-Agent` / retries:** Public APIs reject anonymous scripts or fail on transient `429`/`503` spikes.
3. **Success Criteria:**
   - Direct `search_web.invoke(...)` returns formatted live results, and the tool-bound Gemini agent calls `search_web` and cites the retrieved URL.

## What We Learned (Observed From Live Run)

- Wikipedia Search API returned live results for `"Model Context Protocol"` (including Wikipedia's `Model Context Protocol`, `Agent harness`, and `Agent2Agent` articles).
- Gemini bound to `search_web` cleanly invoked `search_web({'query': 'HMAC'})` and summarized it with the verified Wikipedia URL (`https://en.wikipedia.org/wiki/HMAC`).
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

