# Phase 5.4.1 · LangSmith Tracing (`01-langsmith-tracing`)

Instruments an existing LangGraph agent (reused from [06-evaluation/03-trajectory-eval](../../06-evaluation/03-trajectory-eval/main.py)) with **LangSmith** `@traceable`, `run_name`, `tags`, and `metadata`, plus explicit tracer flushing and local span summary printing.

## How to Run

1. Set `GEMINI_API_KEY` and `LANGSMITH_API_KEY` in `.env`.
2. Run:
   ```bash
   python 08-observability/01-langsmith-tracing/main.py
   ```

## Senior Engineer Contract

1. **Job Contract:** Initialize LangSmith tracing before importing LangChain, wrap an existing multi-step agent execution with `@traceable`, attach filterable `tags` and `metadata`, flush traces before script exit, and print both the LangSmith URL and a local span summary.
2. **What Can Go Wrong:**
   - **Import-order bug:** Calling `load_dotenv()` or setting `LANGSMITH_TRACING=true` *after* importing `langchain` silently skips trace capture.
   - **Dropped CLI traces:** Short-lived scripts exit before background trace queues finish uploading unless `wait_for_all_tracers()` is called.
   - **Unfilterable traces:** Missing `run_name`, `tags`, and `metadata` makes production debugging across hundreds of runs painful.
3. **Success Criteria:**
   - Script logs project name, prints the live LangSmith trace URL (and Run ID), flushes cleanly, and shows the full Human → LLM ToolCall → Tool Output → LLM Final span sequence.

## What We Learned (Observed From Live Run)

- Setting `LANGSMITH_TRACING=true` and `LANGSMITH_PROJECT` **before** importing `langchain_*` + calling `wait_for_all_tracers()` uploaded the complete 6-step run tree to LangSmith project `agentic-concepts-phase5` in `3.71s`.
- `@traceable` captured the parent chain (`Run ID: 01a23260-3ba6-7c6f-a9d4-2c93b11e202f`) and returned a direct clickable LangSmith trace URL alongside the local span printout.
- Next upgrade (secret redaction in traces) saved in [CHALLENGE.md](CHALLENGE.md).

