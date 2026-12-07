# Challenge 17-03 · Process 5× 50KB Log Dumps Without Context Overflow

> **Domain:** Large Log & Dataset Explorer · **Builds on:** [main.py](main.py)

## Why This Matters

In real incident investigations, you don't inspect one log file—you pull logs from 5 microservices (`api-gateway`, `auth`, `checkout`, `payments`, `worker`), each 50KB+ (`250KB+` total!). Without eviction and summarization, a single investigation exceeds prompt limits or blows past cost targets.

## Your Mission

1. **Seed 5 Services × 50KB+ Log Dumps:**
   - Update `fetch_service_log_dump(service)` to produce ~55KB (600+ lines) per service for 5 services, planting 1 unique root-cause anomaly in each (e.g. cascading `trace_id=tr-9981` across all 5 logs!).
2. **Configure Explicit Eviction + Summarization Thresholds:**
   - Mount `FilesystemMiddleware(tool_token_limit_before_evict=4000)` and track the maximum `context_chars` seen by Gemini in any single turn via `@wrap_model_call`.
3. **Verify Full Multi-Service Correlation Under Budget:**
   - Ask the agent to trace `trace_id=tr-9981` across all 5 services and reconstruct the exact failure timeline.
   - Assert:
     - All 5 dumps were evicted to `/large_tool_results/` (`>= 5` files in VFS).
     - Peak `context_chars` in any model call stayed `< 25,000` chars despite `> 275,000` chars of raw log volume!
