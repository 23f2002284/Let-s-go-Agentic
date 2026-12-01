# Phase 6.2.1 · Rolling Summarization Memory (`01-summarization-memory`)

Automatically compresses older conversation turns into a `running_summary` when buffered history exceeds `SUMMARIZE_THRESHOLD_CHARS` while keeping the most recent 2 turns (`KEEP_RECENT_MESSAGES=4`) verbatim.

## How to Run

```bash
python 12-memory/01-summarization-memory/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Maintain bounded working memory across multi-turn chats by compressing older turns into a running summary without dropping concrete entity names, IDs, or numbers.
2. **What Can Go Wrong:**
   - **Summarizing away exact IDs:** Generic summaries drop `"ws_horizon_77"` unless explicitly instructed to preserve IDs and numbers.
   - **Never triggering compression:** Keeping thresholds too high makes tests never verify compression; keeping `KEEP_RECENT_MESSAGES` too small breaks immediate follow-ups.
3. **Success Criteria:**
   - Compression triggers at least once during the 5-turn chat and Turn 5 accurately recalls `Aarav`, `ws_horizon_77`, and `Pro`.

## What We Learned (Observed From Live Run)

- Across 5 turns, compression fired 3 times while keeping the verbatim buffer capped at 4 messages (`2` turns).
- Turn 5 accurately recalled `Aarav`, `ws_horizon_77`, and `Pro` from the compressed running summary even though Turn 1 had rotated out of the verbatim buffer.
- Token-budget upgrade saved in [CHALLENGE.md](CHALLENGE.md).

