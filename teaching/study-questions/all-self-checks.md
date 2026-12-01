# Study & Self-Check Questions

All concept self-check questions compiled in one place for solo review and friend quiz sessions.

---

## Core Fundamentals (Levels 1–4)

- **T-01 · What Is a Tool?**
  *Can you name 3 tools a "travel booking agent" would need?*
- **T-02 · The ReAct Loop**
  *What happens if the "Observe" step is missing?*
- **T-03 · Memory & State**
  *Which type of memory would you use to let an agent remember your name across different days?*
- **T-04 · Router Agents**
  *What could go wrong if a router misclassifies an input? Give a real example.*
- **T-05 · Plan-and-Solve**
  *Why might "just winging it" (no planning step) lead to worse results on complex tasks?*
- **T-06 · Reflection**
  *What stops a reflection loop from running forever? What's the exit condition?*
- **T-07 · Orchestrator-Worker**
  *What information does a worker agent need to receive to do its job well?*
- **T-08 · Agent Hand-offs**
  *What information must be included in a "hand-off message" so the next agent doesn't have to start from scratch?*
- **T-09 · Human-in-the-Loop**
  *List 5 agent actions that should ALWAYS require human approval.*
- **T-10 · Stateful Graphs**
  *Why is checkpointing especially important for agents that run for 10+ minutes?*

---

## Phase 5–6 Deep Concepts

- **T-11 · RAG (Retrieval-Augmented Generation)**
  *What is the difference between "the model knows something" (parametric) and "the model looked it up" (RAG)?*
  - **Lab check (from `05-rag/01-basic-rag`):** Why can setting a naive distance or cross-encoder threshold (`ce > 0`) accidentally drop valid paraphrased queries?
  - **Lab check (from `05-rag/02-agentic-rag`):** How does tracking `search_count` in graph state protect an Agentic RAG loop on out-of-corpus queries?
- **T-12 · Evaluation & Testing**
  *Why can't you just use `assert output == expected_answer` to test an agent?*
  - **Lab check (from `06-evaluation/01-unit-testing-tools`):** Why should unit test seams (like `DOCS_ROOT` or `_fetch_workspace_record`) live at the module level instead of as parameters on the `@tool` function?
  - **Lab check (from `06-evaluation/02-llm-as-judge`):** Why do we put `reasoning` *before* `faithfulness_score` and `completeness_score` in `JudgeVerdict`?
- **Async & Streaming (Phase 5.3):**
  - **Lab check (from `07-async/01-async-tool-calls`):** Why does `asyncio.gather(..., return_exceptions=True)` matter when 1 of 3 parallel tools times out?
  - **Lab check (from `07-async/02-streaming-agent`):** Why must we filter out `tool_call_chunks` inside `on_chat_model_stream` when building a streaming tool-using agent?
- **Observability & Tracing (Phase 5.4):**
  - **Lab check (from `08-observability/01-langsmith-tracing`):** Why must `LANGSMITH_TRACING=true` be set *before* importing `langchain_*`, and why should short CLI scripts call `wait_for_all_tracers()`?
  - **Lab check (from `08-observability/02-custom-callbacks`):** Why should callback start times be keyed by `run_id` rather than a single `self.start_time` attribute?
- **T-13 · Prompt Engineering**
  *Rewrite this prompt to be more specific: "Summarize this text."*
  - **Lab check (from `11-prompting/02-prompt-templates`):** Why should Jinja2 prompt rendering enable `StrictUndefined` instead of silently rendering missing variables as empty strings?
- **T-14 · Agent Security**
  *What is the fundamental separation that prevents prompt injection? (Hint: think about data vs. instructions.)*
  - **Lab check (from `10-security/01-prompt-injection`):** Why is removing dangerous tools (`least privilege`) safer than only telling the LLM "ignore prompt injections"?
  - **Lab check (from `10-security/03-tool-sandboxing`):** How did `importlib` or `().__class__.__base__.__subclasses__()` defeat a naive AST import blocklist, and how do we fix both?
- **Real Tools, Memory, Protocols & Cost (Phases 5.5–6.4):**
  - **Lab check (`09-real-tools/04-mcp-server`):** Why must a stdio MCP server *never* call `print(...)` to `stdout`?
  - **Lab check (`12-memory/02-vector-long-term`):** Why did `k=3` drop the user's tech-stack fact when 4 profile facts were stored, and why must every vector memory query filter by `user_id`?
  - **Lab check (`13-protocols/01-message-passing`):** What prevents two agents communicating over `asyncio.Queue` from deadlocking forever?
  - **Lab check (`14-cost/02-semantic-cache`):** What goes catastrophically wrong if `MAX_CACHE_DISTANCE` is set too loosely (say `0.40` instead of `0.16`) between `"HTTP 429"` and `"HTTP 401"`?

