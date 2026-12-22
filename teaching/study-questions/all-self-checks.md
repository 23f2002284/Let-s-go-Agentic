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

---

## Modern Production & Framework Pillars (Levels 04.3–18 & `T-15`–`T-22`)

- **T-18 · Durable HITL & Sagas:**
  *Why do side effects placed BEFORE `interrupt()` inside a LangGraph node run twice on resume — and why must `idempotency_key`s never use `uuid4()` inside a retry loop?*
  - **Lab check (`04-production-and-control/03-durable-hitl-sqlite`):** What allows Process B (a brand-new Python PID) to resume `wire-finops-001` at `human_approval` without re-running `draft_wire`?
  - **Lab check (`04-production-and-control/04-idempotency-and-sagas`):** Why must Saga compensations execute in reverse LIFO order AND carry their own deterministic `idempotency_key`s?
- **Hybrid Retrieval (`05-rag/04-hybrid-bm25-rrf`):**
  - **Lab check (`05-rag/04-hybrid-bm25-rrf`):** Why does Reciprocal Rank Fusion (`1 / (k + rank)`) beat directly summing raw BM25 and Dense similarity scores, and why do we index small child chunks but pass full parent runbooks to the LLM?
- **LangGraph Multi-Mode Streaming (`07-async/04-langgraph-streaming-modes`):**
  - **Lab check (`07-async/04-langgraph-streaming-modes`):** How does the yielded tuple shape change between `stream_mode="updates"`, `stream_mode=["updates", "custom"]`, and adding `subgraphs=True` — and how does `astream_events(..., version="v3")` differ from `v2`?
- **Native LangGraph `BaseStore` (`12-memory/04-langgraph-store`):**
  - **Lab check (`12-memory/04-langgraph-store`):** Why does LangGraph separate the **checkpointer** (`MemorySaver`/`SqliteSaver` keyed by `thread_id`) from **`BaseStore`** (`InMemoryStore` keyed by `(namespace, key)`) instead of putting user profile facts inside `AgentState`?
- **LangChain v1+ `create_agent` & Middleware (`15-langchain-v1-harness/01-create-agent-and-middleware`):**
  - **Lab check (`15-01`):** How do `@dynamic_prompt`, `@wrap_model_call`, and `@wrap_tool_call` let one compiled `create_agent` enforce environment policies and telemetry across `staging` vs `prod` without rebuilding the agent?
- **Resilience & PII Middleware (`15-langchain-v1-harness/02-resilience-and-pii-middleware`):**
  - **Lab check (`15-02`):** Why is `apply_to_tool_results=True` critical on `PIIMiddleware`, and why did a Luhn-invalid card string bypass the default `credit_card` detector until a Luhn-valid number was used?
- **T-15 · LangChain v1+ Middleware & `ToolRuntime` (`15-03`):**
  *Why is passing `tenant_id` and `role` through `context_schema` + `ToolRuntime` fundamentally safer than making them parameters on a `@tool` function — and why must state lists updated by parallel `Command`-returning tools use `Annotated[list[str], operator.add]`?*
- **T-16 · Context Engineering, Offloading & KV Caching (`15-04`):**
  *Why should volatile timestamps or `request_id`s live at the tail of the latest `HumanMessage` instead of inside `SystemMessage`, and what is the trade-off between `LLMToolSelectorMiddleware` and KV-cache prefix stability?*
  - **Lab check (`15-04`):** Why did sharing one DuckDB connection across parallel `ToolNode` tool calls raise `ResourceInUseException`, and how does `DB_CONN.cursor()` fix it?
- **Structured Output Strategies (`15-langchain-v1-harness/05-structured-output-strategies`):**
  - **Lab check (`15-05`):** When narrowing structured output dynamically inside `@wrap_model_call` with `ToolStrategy`, why must you declare the Union (`SimpleInvoice | DetailedContractAudit`) at `create_agent(...)` time rather than introducing a brand-new schema inside middleware?
- **Dynamic `Send(...)` Map-Reduce (`16-langgraph-advanced/01-send-map-reduce`):**
  - **Lab check (`16-01`):** Why must the `findings` list in `AuditorState` use `Annotated[list[dict], operator.add]` when fanning out $N$ parallel `Send("audit_file", ...)` workers, and why should each `Send` pass an isolated `AuditWorkerInput` rather than the full state?
- **T-17 · `Send` & `Command` Routing (`16-02`):**
  *When should you use `Send(...)` vs `Command(goto=...)`, and what happens if you attach a static `add_edge(subgraph, next_node)` when the subgraph also uses `Command(graph=Command.PARENT, goto="escalate")`?*
- **Subgraphs & Composition (`16-langgraph-advanced/03-subgraphs-and-composition`):**
  - **Lab check (`16-03`):** When should a nested subgraph use a **private schema** behind an adapter node instead of sharing `DueDiligenceState`, and what does `compile(checkpointer=True)` enable for `get_state(config, subgraphs=True)`?
- **T-19 · Subgraphs & Functional API (`16-04`):**
  *When should you isolate a subgraph with a private schema + adapter instead of sharing `AgentState` — and why must external API calls inside `@entrypoint` always be wrapped in `@task`?*
- **`RemainingSteps` & Budget Guards (`16-langgraph-advanced/05-remaining-steps-and-guards`):**
  - **Lab check (`16-05`):** Why must a loop guard pivot to `synthesize_brief` when `remaining_steps <= 2` instead of `remaining_steps <= 0`, and why should the synthesis prompt explicitly receive `pending_competitors`?
- **DeepAgents Basics & `write_todos` (`17-deep-agents/01-deep-agent-basics-and-todos`):**
  - **Lab check (`17-01`):** What default tools does `create_deep_agent` mount in `deepagents 0.7`, why do you add `TodoListMiddleware()`, and how does maintaining `todos` in graph state prevent drift on long-horizon tasks?
- **DeepAgents Backends & VFS (`17-deep-agents/02-backends-and-virtual-fs`):**
  - **Lab check (`17-02`):** How do `StateBackend`, `FilesystemBackend(virtual_mode=True)`, and `StoreBackend` differ in persistence & host access when mounted under `CompositeBackend`, and why should `virtual_mode=True` stay enabled?
- **T-20 · DeepAgents Harness & Context Eviction (`17-03`):**
  *Why does `grep` on an evicted `/large_tool_results/` file silently return only the file path unless `output_mode="content"` is passed — and how do `StateBackend`, `FilesystemBackend`, and `StoreBackend` differ across `thread_id`s?*
- **DeepAgents SubAgents & `CompiledSubAgent` (`17-deep-agents/04-subagents-and-compiled-subagents`):**
  - **Lab check (`17-04`):** When would you pick `SubAgent(mode="isolated")`, `SubAgent(mode="fork")`, or a custom LangGraph `CompiledSubAgent` — and what key MUST every `CompiledSubAgent` runnable include in its state schema?
- **T-21 · `SKILL.md` Progressive Disclosure & `BaseStore` (`17-05`):**
  *How does `SKILL.md` progressive disclosure keep prompt size flat as you add 50+ skills — and how do `MemoryMiddleware` (`/memories/AGENTS.md`) and native `BaseStore` semantic search (`store.search`) complement each other?*
- **Per-Tool `interrupt_on` & Sandboxes (`17-deep-agents/06-hitl-interrupt-on-and-sandboxes`):**
  - **Lab check (`17-06`):** How do `approve`, `edit`, and `reject` decisions inside `Command(resume={"decisions": [...]})` differ in what executes and what gets fed back to the model — and why must `len(decisions)` match `len(action_requests)` in batched mode?
- **Multimodal Vision & PDF Extraction (`18-multimodal-and-serving/01-multimodal-vision-and-pdfs`):**
  - **Lab check (`18-01`):** How do LangChain v1's `base64` content blocks differ for PNG images vs PDFs, and why should FinOps agents pair `with_structured_output` with a deterministic Python sum check?
- **T-22 · Hybrid RAG & Multimodal Browser Loops (`18-02`):**
  *Why does Reciprocal Rank Fusion (`1 / (k + rank)`) avoid brittle score-scaling bugs between BM25 and vector distance, and why should a Playwright browser agent combine compact DOM selectors with Vision screenshots instead of relying on either alone?*
- **FastAPI SSE Agent Server (`18-multimodal-and-serving/03-fastapi-sse-agent-server`):**
  - **Lab check (`18-03`):** Why should an async FastAPI agent server use `AsyncSqliteSaver` inside `lifespan` instead of sync `SqliteSaver`, and how does the SSE generator distinguish a mid-run `interrupt()` pause from normal completion?


---

## Phase 9 · Frontier Agent Concepts (`CMU 11-768` Track)

- **T-23 · Test-Time Search, Tournament Voting & `RLM` Context Offloading (`22-search-and-inference/01-search-reranking-and-rlm`):**
  *Why does clustering candidates by execution output (`MBR-Exec`) outperform text-level majority voting on coding tasks — and why does keeping a 200KB log inside a Python REPL variable (`RLM`) outperform repeatedly summarizing that log into chat history?*
- **T-24 — Reliability (`pass^k`), Mutant Verifier Auditing & Trace Forensics:**  
  *Why can a `66.7% pass@1` agent collapse to near-zero `pass^4`, why must every deterministic verifier be tested against an intentionally defective `bypass_mutant` + calibrated with `macro_mcc`, and how do `Hodoscope` density-diffing and `Docent` pairwise synthesis beat sequential log reading?*
- **12-05 (`T-21+`) — Online Skill Induction, `Mem0` CRUD & `TroVE` Pruning:**  
  *Why does compiling verified Python skills (`ASI`/`SkillWeaver`) outperform natural-language workflow tips (`AWM`) on repetitive tasks, and why must `Mem0` run `UPDATE`/`DELETE` conflict resolution while `TroVE` prunes under-used skills?*
- **T-25 — Programmatic Tool Calling, Unified Diffs & Credential Brokering:**  
  *Why do simplified unified diffs (`@@ ... @@`) beat `SEARCH/REPLACE`, how does `CodeAct` cut tool round-trips while keeping `UPSTREAM_SECRET` out of `subprocess.env`, and why can an orphaned `tool_call_id` brick a persisted agent thread?*
- **10-04 (`T-14+`) — `AI Control`, Containment Boundaries & Earned Autonomy:**  
  *Why does a runtime monitor with `90%` recall and `1%` false-positive rate still produce `>52%` false alerts at a `1%` base attack rate, and why must `OpenShell` / dual-agent boundaries strip shared mutable scratchpads alongside end-of-tool-output injections?*
- **T-26 — Agent Post-Training (`SFT`, `Dr. GRPO`, `Async RL` & `TITO`):**  
  *Why must SFT/RL set `m_t = 0` on environment observations with `L-1:L-1+c` target shifting, how does `<think>`-stripping break Sequence Extension, and why do `Dr. GRPO` + `DAPO` + `PPO` clipping stabilize async agent RL?*
- **T-27 — Corrective RAG (`CRAG`) & `Self-RAG`:**  
  *In `CRAG`, why must `CORRECT + INCORRECT` stay on local sentence refinement instead of triggering external web fallback, and what separates `IsSup` (faithfulness/citations) from `IsUse` (utility) in `Self-RAG`?*
- **T-28 — LangGraph Production Internals, Full-Spec `FastMCP` & Dynamic Prioritization:**  
  *How do `get_state_history` + `update_state(..., as_node=...)` and `CachePolicy(InMemoryCache)` avoid re-running upstream nodes, why must multi-server MCP clients prefix tools (`ops__`/`billing__`), and why does dynamic `(value * urgency) / (effort * risk)` re-ranking beat a static queue on incident triage?*

---

## Phase 10 · Stanford CS329Z Additions (`24-cs329z-additions/`)

- **`24-01` — `ColBERT` Late Interaction (`MaxSim`) & `RAPTOR` Hierarchical RAG:**  
  *Why does single-vector bi-encoder (`DPR`) mean pooling dilute multi-aspect queries buried in boilerplate, how does `ColBERT` avoid cross-encoder query-time cost, and why does `RAPTOR` search a collapsed tree (`Level 0` + `Level 1+`) instead of root summaries only?*
- **`24-02` — `ReWOO`, `MAST` Failure Taxonomy & Multi-Agent Scaling Laws:**  
  *How does `ReWOO` cut `ReAct`'s sequential LLM round-trips via `#E1` placeholder resolution, what are the 3 `MAST` multi-agent failure meta-categories, and when does a single agent beat a 4-agent team?*
- **T-29 · Declarative `DSPy`, `MIPROv2` & `GEPA` Optimization (`24-03`):**  
  *Why does supplying explicit textual diagnostics inside `GEPAFeedbackMetric` enable `dspy.GEPA` to outperform naive scalar-reward optimization in fewer rollouts, and how does Pareto selection prevent prompt bloat?*
- **T-30 · Data Flywheels, `4-Tuple` Evals, Criteria Drift & `AutoLibra` (`24-04`):**  
  *What four invariants belong in every rigorous benchmark task (`4-Tuple`), what causes Criteria Drift between pre-written rubrics and post-hoc human trace reviews, and how does `AutoLibra` close that gap?*
- **T-31 · Contextual Integrity (`PrivacyLens`), `MAST`, `ColBERT` & Proactive `GUM` (`24-05`, `24-06`):**  
  *Why can a workplace assistant pass every regex PII detector yet still fail a `PrivacyLens` check, how can quasi-identifiers re-identify anonymized summaries (`k-anonymity`), and how does Horvitz Expected Utility decide between `SILENT_NOOP`, `BACKGROUND_PREP`, and `PROACTIVE_SUGGEST`?*
