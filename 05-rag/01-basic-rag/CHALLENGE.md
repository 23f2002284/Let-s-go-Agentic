# Challenge 5.1: The Orphan Chunk & Confidence Gate

> Saved for later — complete after finishing the core modules!

## The Problem We Observed in Basic RAG

1. **Orphaned chunks:** Splitting [webhooks.txt](docs/webhooks.txt) separated `2. Retry Schedule` (`chunk_1`) from Attempts 4–5 (`chunk_2`).
2. **Wasted LLM calls:** For out-of-corpus queries (Test 4: GraphQL / OAuth2 PKCE), ChromaDB still returned 3 irrelevant chunks (`dist=0.3620–0.3663`) and paid for an LLM call just to say `"I don't have that information in the docs."`
3. **Distance overlap trap:** In Test 2 (compound query), the second needed chunk (`webhooks.txt::chunk_0`) had `dist=0.4520`, which is *higher* than Test 4's best irrelevant match (`0.3620`)!

## Your Mission (3 Upgrades)

1. **Context-Preserving Chunks ([ingest.py](ingest.py)):**
   Prepend a lightweight context header to every chunk before embedding (e.g., `[File: webhooks.txt | Section: 2. Retry Schedule]`) so split chunks never lose their section context. Re-run `ingest.py`.
2. **Distance Confidence Gate ([main.py](main.py)):**
   Add a `max_distance` gate that short-circuits and returns `"I don't have that information in the docs."` **without calling `llm.invoke()`** (print `[Gate: skipped LLM call]`).
   - *Watch out:* Handle the distance trade-off carefully so Test 2's compound answer isn't accidentally blocked while Test 4 skips the LLM!
3. **Stress-Test With a 4th Doc:**
   Add `docs/errors.txt` with 3 custom error codes (`PULSE_401`, `PULSE_429`, `PULSE_503`), re-index, and verify:
   - Error code query passes with `[errors.txt]` citation.
   - Test 2 (compound query) still retrieves both answers.
   - Test 4 triggers `[Gate: skipped LLM call]` with **zero LLM calls**.
