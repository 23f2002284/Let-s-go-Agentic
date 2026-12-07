# Challenge 07-04 · Dual Consumer (Live Token Stream + Subgraph Progress Bar)

> **Domain:** Live ETL / Data Pipeline Monitor · **Builds on:** [main.py](main.py)

## Why This Matters

Real agent UIs separate **status telemetry** (a progress bar or step spinner driven by `"custom"` events from deep subgraphs) from **chat text** (live `"messages"` tokens) and **audit state** (`"updates"`), routing each channel to its own UI widget without interleaving text.

## Your Mission

1. **Parallel Multi-Partition Subgraph Fan-Out:**
   - Extend the ETL pipeline so 3 partitions (`us-east`, `eu-west`, `ap-south`) run concurrently and each emits `{"partition": ..., "step": i, "total": 4}` custom progress events via `get_stream_writer()`.
2. **Dual Async Queue Consumer:**
   - Push `"custom"` events into `progress_queue` and `"messages"` tokens into `token_queue`.
   - Render a clean live ASCII progress summary (`[us-east: 4/4 | eu-west: 3/4 | ap-south: 4/4]`) independently of the buffered/streaming final LLM summary.
3. **Error Resilience:**
   - Inject a transient warning in one partition's custom stream (`{"level": "WARN", "msg": "14 malformed rows quarantined"}`) and assert the dual consumer captures the warning in its telemetry summary without corrupting the streamed LLM narrative.
