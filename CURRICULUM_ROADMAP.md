# Agentic Engineering Mastery — Step-by-Step Roadmap

> Your living, one-by-one execution tracker covering **Core Patterns**, **LangChain v1+ Harness & Middleware**, **LangGraph Production Primitives**, **DeepAgents (`deepagents`)**, **Multimodal & Serving**, **Standalone Challenges**, **Mini Projects**, and **Portfolio Capstones**.
>
> **Design Principle — Multi-Domain Rotation (Not RAG-Only):**
> `05-rag/` owns Retrieval & Hybrid Search. Every new lesson, challenge, mini-project, and capstone rotates across **7 real-world agentic domains**:
> 1. **SWE / CI** (repo refactoring, AST/pytest repair, PR review)
> 2. **FinOps / Transactional Ops** (idempotency, Saga rollbacks, tiered approvals, PII safety)
> 3. **Data / SQL Analytics** (DuckDB/SQL generation, 40KB result eviction, chart inspection)
> 4. **SRE / Incident Response** (trace correlation, model fallback, `Command` escalation)
> 5. **Browser / Visual QA** (Playwright DOM + screenshot loops, visual regression)
> 6. **Logistics / Planning & Research** (`write_todos`, multi-constraint scheduling, synthesis)
> 7. **Adversarial Security & Coaching** (red-team injection harnesses, `BaseStore` rubrics)

---

## How to Work Through This One by One

1. **Install / upgrade dependencies** when ready for Phases 15–18:
   ```powershell
   pip install -r requirements.txt
   # Optional for browser lessons (18-02, MP-6, Capstone 5):
   playwright install chromium
   ```
2. **Pick the next unchecked `[ ]` item** in order.
3. **Read the Concept Card** (`teaching/concept-cards/`) first if one exists.
4. **Run the lesson (`main.py`)**, then complete its **`CHALLENGE.md`** and run its verification (`pytest` or assertions) before checking the box `[x]`.
5. Keep [TODOS.md](TODOS.md) synced as you complete milestones.

---

## Part 1 · Core Foundations & Production Control (`01`–`04`)

### 01 · Fundamentals (`01-fundamentals/`)
- [x] `01-fundamentals/01-tool-calling/` — `@tool` schemas & local execution loop ([README](01-fundamentals/01-tool-calling/README.md))
- [ ] 🎯 Challenge `01-01`: Multi-Currency Expense Parser & Bad-Arg Recovery ([CHALLENGE.md](01-fundamentals/01-tool-calling/CHALLENGE.md)) · *Domain: FinOps*
- [x] `01-fundamentals/02-react-loop-from-scratch/` — Thought → Action → Observation loop ([README](01-fundamentals/02-react-loop-from-scratch/README.md))
- [ ] 🎯 Challenge `01-02`: Loop-Detection Circuit Breaker & Safe Math AST ([CHALLENGE.md](01-fundamentals/02-react-loop-from-scratch/CHALLENGE.md)) · *Domain: SWE / Reliability*
- [x] `01-fundamentals/03-memory-management/` — Sliding context window & truncation ([README](01-fundamentals/03-memory-management/README.md))
- [ ] 🎯 Challenge `01-03`: Pinned Invariant Slot + Tool-Pair-Safe Window ([CHALLENGE.md](01-fundamentals/03-memory-management/CHALLENGE.md)) · *Domain: Personal Ops*

### 02 · Agent Patterns (`02-agent-patterns/`)
- [x] `02-agent-patterns/01-router-agent/` — JSON intent classification & dispatch ([README](02-agent-patterns/01-router-agent/README.md))
- [ ] 🎯 Challenge `02-01`: Confidence-Threshold Router & Clarify Fallback ([CHALLENGE.md](02-agent-patterns/01-router-agent/CHALLENGE.md)) · *Domain: Support / Order Triage*
- [x] `02-agent-patterns/02-plan-and-solve/` — Planner (Pro) + Executor (Flash) ([README](02-agent-patterns/02-plan-and-solve/README.md))
- [ ] 🎯 Challenge `02-02`: Mid-Flight Dynamic Replanner on Step Failure ([CHALLENGE.md](02-agent-patterns/02-plan-and-solve/CHALLENGE.md)) · *Domain: Logistics*
- [x] `02-agent-patterns/03-reflection-and-critique/` — Generator ↔ Critic loop ([README](02-agent-patterns/03-reflection-and-critique/README.md))
- [ ] 🎯 Challenge `02-03`: Real `pytest` Execution Gate for Reflection ([CHALLENGE.md](02-agent-patterns/03-reflection-and-critique/CHALLENGE.md)) · *Domain: SWE*

### 03 · Multi-Agent Systems (`03-multi-agent/`)
- [x] `03-multi-agent/01-orchestrator-workers/` — Leader delegation to specialized workers ([README](03-multi-agent/01-orchestrator-workers/README.md))
- [ ] 🎯 Challenge `03-01`: 2-Stage Dependency DAG Orchestrator ([CHALLENGE.md](03-multi-agent/01-orchestrator-workers/CHALLENGE.md)) · *Domain: Editorial / Market Research*
- [x] `03-multi-agent/02-agent-hand-offs/` — Creator / Critic / Verifier consensus chat ([README](03-multi-agent/02-agent-hand-offs/README.md))
- [ ] 🎯 Challenge `03-02`: Typed Pydantic Hand-off Baton + Anti-Ping-Pong Hop Limit ([CHALLENGE.md](03-multi-agent/02-agent-hand-offs/CHALLENGE.md)) · *Domain: Architecture Review*

### 04 · Production, Control & Reliability (`04-production-and-control/`)
- [x] `04-production-and-control/01-human-in-the-loop/` — Tool-level approval check ([README](04-production-and-control/01-human-in-the-loop/README.md))
- [ ] 🎯 Challenge `04-01`: Risk-Tiered Policy (`READ`/`WRITE`/`DESTRUCTIVE`) + Audit Log ([CHALLENGE.md](04-production-and-control/01-human-in-the-loop/CHALLENGE.md)) · *Domain: SRE*
- [x] `04-production-and-control/02-stateful-graphs/` — `StateGraph` + `MemorySaver` + `get_state_history` ([README](04-production-and-control/02-stateful-graphs/README.md))
- [ ] 🎯 Challenge `04-02`: Time-Travel Debugger (`update_state` & Timeline Fork) ([CHALLENGE.md](04-production-and-control/02-stateful-graphs/CHALLENGE.md)) · *Domain: Ops State*
- [x] **NEW** `04-production-and-control/03-durable-hitl-sqlite/` — `SqliteSaver` + `interrupt()` + `Command(resume=...)` across process restarts · *Domain: FinOps Wire Approval* ([README](04-production-and-control/03-durable-hitl-sqlite/README.md))
- [ ] 🎯 Challenge `04-03`: Multi-Approver Async Resume & Rejection Edit Loop ([CHALLENGE.md](04-production-and-control/03-durable-hitl-sqlite/CHALLENGE.md)) · *Domain: FinOps*
- [x] **NEW** `04-production-and-control/04-idempotency-and-sagas/` — Deterministic `idempotency_key` ledger + Saga compensating rollbacks · *Domain: E-Commerce Fulfillment* ([README](04-production-and-control/04-idempotency-and-sagas/README.md))
- [ ] 🎯 Challenge `04-04`: Double-Retry Stress Test & Partial-Failure Rollback Verification ([CHALLENGE.md](04-production-and-control/04-idempotency-and-sagas/CHALLENGE.md)) · *Domain: E-Commerce*

---

## Part 2 · Depth & Production Systems (`05`–`14`)

### 05 · RAG (`05-rag/`)
- [x] `05-rag/01-basic-rag/` — ChromaDB + Gemini embeddings ([CHALLENGE.md](05-rag/01-basic-rag/CHALLENGE.md))
- [ ] 🎯 Challenge `05-01`: Orphan Chunk Header & Confidence Gate
- [x] `05-rag/02-agentic-rag/` — Agent decides when to retrieve ([CHALLENGE.md](05-rag/02-agentic-rag/CHALLENGE.md))
- [ ] 🎯 Challenge `05-02`: Multi-Hop Query Rewriting + Tool Calculation
- [x] `05-rag/03-rag-with-reranking/` — Cross-encoder reranker ([CHALLENGE.md](05-rag/03-rag-with-reranking/CHALLENGE.md))
- [ ] 🎯 Challenge `05-03`: Hybrid Gate Tuning & Repo-Wide RAG
- [x] **NEW** `05-rag/04-hybrid-bm25-rrf/` — BM25 + Dense Vector + Reciprocal Rank Fusion + Parent-Child chunks · *Domain: Error-Code & Runbook Lookup* ([README](05-rag/04-hybrid-bm25-rrf/README.md))
- [ ] 🎯 Challenge `05-04`: Exact Error-Code Recall Benchmark (BM25 vs Dense vs RRF) ([CHALLENGE.md](05-rag/04-hybrid-bm25-rrf/CHALLENGE.md))

### 06 · Evaluation (`06-evaluation/`)
- [x] `06-evaluation/01-unit-testing-tools/` ([CHALLENGE.md](06-evaluation/01-unit-testing-tools/CHALLENGE.md)) · [ ] Challenge `06-01`
- [x] `06-evaluation/02-llm-as-judge/` ([CHALLENGE.md](06-evaluation/02-llm-as-judge/CHALLENGE.md)) · [ ] Challenge `06-02`
- [x] `06-evaluation/03-trajectory-eval/` ([CHALLENGE.md](06-evaluation/03-trajectory-eval/CHALLENGE.md)) · [ ] Challenge `06-03`
- [x] `06-evaluation/04-regression-suite/` ([CHALLENGE.md](06-evaluation/04-regression-suite/CHALLENGE.md)) · [ ] Challenge `06-04`

### 07 · Async & Streaming (`07-async/`)
- [x] `07-async/01-async-tool-calls/` ([CHALLENGE.md](07-async/01-async-tool-calls/CHALLENGE.md)) · [ ] Challenge `07-01`
- [x] `07-async/02-streaming-agent/` ([CHALLENGE.md](07-async/02-streaming-agent/CHALLENGE.md)) · [ ] Challenge `07-02`
- [x] `07-async/03-concurrent-subagents/` ([CHALLENGE.md](07-async/03-concurrent-subagents/CHALLENGE.md)) · [ ] Challenge `07-03`
- [x] **NEW** `07-async/04-langgraph-streaming-modes/` — `stream_mode=["updates", "messages", "custom"]`, `subgraphs=True`, `get_stream_writer()`, `astream_events(..., version="v3")` · *Domain: Live ETL / Data Pipeline Monitor* ([README](07-async/04-langgraph-streaming-modes/README.md))
- [ ] 🎯 Challenge `07-04`: Dual Consumer (Live Token Stream + Subgraph Progress Bar) ([CHALLENGE.md](07-async/04-langgraph-streaming-modes/CHALLENGE.md))

### 08 · Observability (`08-observability/`)
- [x] `08-observability/01-langsmith-tracing/` ([CHALLENGE.md](08-observability/01-langsmith-tracing/CHALLENGE.md)) · [ ] Challenge `08-01`
- [x] `08-observability/02-custom-callbacks/` ([CHALLENGE.md](08-observability/02-custom-callbacks/CHALLENGE.md)) · [ ] Challenge `08-02`
- [x] `08-observability/03-structured-logging/` ([CHALLENGE.md](08-observability/03-structured-logging/CHALLENGE.md)) · [ ] Challenge `08-03`

### 09 · Real Tools (`09-real-tools/`)
- [x] `09-real-tools/01-web-search-tool/` ([CHALLENGE.md](09-real-tools/01-web-search-tool/CHALLENGE.md)) · [ ] Challenge `09-01`
- [x] `09-real-tools/02-code-execution-tool/` ([CHALLENGE.md](09-real-tools/02-code-execution-tool/CHALLENGE.md)) · [ ] Challenge `09-02`
- [x] `09-real-tools/03-file-system-tools/` ([CHALLENGE.md](09-real-tools/03-file-system-tools/CHALLENGE.md)) · [ ] Challenge `09-03`
- [x] `09-real-tools/04-mcp-server/` ([CHALLENGE.md](09-real-tools/04-mcp-server/CHALLENGE.md)) · [ ] Challenge `09-04`

### 10 · Security (`10-security/`)
- [x] `10-security/01-prompt-injection/` ([CHALLENGE.md](10-security/01-prompt-injection/CHALLENGE.md)) · [ ] Challenge `10-01`
- [x] `10-security/02-input-sanitization/` ([CHALLENGE.md](10-security/02-input-sanitization/CHALLENGE.md)) · [ ] Challenge `10-02`
- [x] `10-security/03-tool-sandboxing/` ([CHALLENGE.md](10-security/03-tool-sandboxing/CHALLENGE.md)) · [ ] Challenge `10-03`

### 11 · Prompting & Structured Output (`11-prompting/`)
- [x] `11-prompting/01-structured-outputs/` ([CHALLENGE.md](11-prompting/01-structured-outputs/CHALLENGE.md)) · [ ] Challenge `11-01`
- [x] `11-prompting/02-prompt-templates/` ([CHALLENGE.md](11-prompting/02-prompt-templates/CHALLENGE.md)) · [ ] Challenge `11-02`
- [x] `11-prompting/03-few-shot-chains/` ([CHALLENGE.md](11-prompting/03-few-shot-chains/CHALLENGE.md)) · [ ] Challenge `11-03`

### 12 · Memory (`12-memory/`)
- [x] `12-memory/01-summarization-memory/` ([CHALLENGE.md](12-memory/01-summarization-memory/CHALLENGE.md)) · [ ] Challenge `12-01`
- [x] `12-memory/02-vector-long-term/` ([CHALLENGE.md](12-memory/02-vector-long-term/CHALLENGE.md)) · [ ] Challenge `12-02`
- [x] `12-memory/03-episodic-memory/` ([CHALLENGE.md](12-memory/03-episodic-memory/CHALLENGE.md)) · [ ] Challenge `12-03`
- [x] **NEW** `12-memory/04-langgraph-store/` — Native LangGraph `BaseStore` / `InMemoryStore` cross-thread namespaces + semantic search · *Domain: Adaptive Coding/Study Mentor* ([README](12-memory/04-langgraph-store/README.md))
- [ ] 🎯 Challenge `12-04`: Multi-User Namespace Isolation & Preference Update Across Threads ([CHALLENGE.md](12-memory/04-langgraph-store/CHALLENGE.md))

### 13 · Protocols (`13-protocols/`)
- [x] `13-protocols/01-message-passing/` ([CHALLENGE.md](13-protocols/01-message-passing/CHALLENGE.md)) · [ ] Challenge `13-01`
- [x] `13-protocols/02-mcp-client/` ([CHALLENGE.md](13-protocols/02-mcp-client/CHALLENGE.md)) · [ ] Challenge `13-02`

### 14 · Cost Optimization (`14-cost/`)
- [x] `14-cost/01-model-router/` ([CHALLENGE.md](14-cost/01-model-router/CHALLENGE.md)) · [ ] Challenge `14-01`
- [x] `14-cost/02-semantic-cache/` ([CHALLENGE.md](14-cost/02-semantic-cache/CHALLENGE.md)) · [ ] Challenge `14-02`

---

## Part 3 · New Modern Framework Pillars (`15`–`18`)

### 15 · LangChain v1+ Harness & Middleware (`15-langchain-v1-harness/`)
- [x] `15-langchain-v1-harness/01-create-agent-and-middleware/` — `create_agent`, `@wrap_model_call`, `@wrap_tool_call`, `@dynamic_prompt` · *Domain: SRE Incident Triage* ([README](15-langchain-v1-harness/01-create-agent-and-middleware/README.md))
- [ ] 🎯 Challenge `15-01`: Role-Based Dynamic Prompt + Per-Tool Latency Telemetry Middleware ([CHALLENGE.md](15-langchain-v1-harness/01-create-agent-and-middleware/CHALLENGE.md))
- [x] `15-langchain-v1-harness/02-resilience-and-pii-middleware/` — `ToolRetryMiddleware`, `ModelFallbackMiddleware`, `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`, `PIIMiddleware` · *Domain: FinTech / Healthcare Intake* ([README](15-langchain-v1-harness/02-resilience-and-pii-middleware/README.md))
- [ ] 🎯 Challenge `15-02`: Chaos-Test Flaky Tools & Prove Zero Raw PII Leaks to Model ([CHALLENGE.md](15-langchain-v1-harness/02-resilience-and-pii-middleware/CHALLENGE.md))
- [x] `15-langchain-v1-harness/03-tool-runtime-and-commands/` — `context_schema` + `ToolRuntime` DI + tools returning `Command(update=...)` · *Domain: Multi-Tenant SaaS Workspace Ops* ([README](15-langchain-v1-harness/03-tool-runtime-and-commands/README.md))
- [ ] 🎯 Challenge `15-03`: Tenant-Scoped Billing/Role Tools Without Exposing Auth Args to LLM ([CHALLENGE.md](15-langchain-v1-harness/03-tool-runtime-and-commands/CHALLENGE.md))
- [x] `15-langchain-v1-harness/04-context-compaction-and-caching/` — Tool-output offloading + prefix-stable KV-cache layout + `LLMToolSelectorMiddleware` · *Domain: SQL & Telemetry Analytics* ([README](15-langchain-v1-harness/04-context-compaction-and-caching/README.md))
- [ ] 🎯 Challenge `15-04`: 10-Turn Heavy-Payload Agent Under Strict Token Budget ([CHALLENGE.md](15-langchain-v1-harness/04-context-compaction-and-caching/CHALLENGE.md))
- [x] `15-langchain-v1-harness/05-structured-output-strategies/` — `ProviderStrategy` vs `ToolStrategy` + dynamic schema upgrade · *Domain: Contract & Invoice Extraction* ([README](15-langchain-v1-harness/05-structured-output-strategies/README.md))
- [ ] 🎯 Challenge `15-05`: Dynamic Schema Escalation (Simple → Detailed Audit) via Middleware ([CHALLENGE.md](15-langchain-v1-harness/05-structured-output-strategies/CHALLENGE.md))

### 16 · LangGraph Advanced Orchestration (`16-langgraph-advanced/`)
- [x] `16-langgraph-advanced/01-send-map-reduce/` — Dynamic parallel `Send(...)` fan-out & reducer state · *Domain: Multi-File Codebase Auditor* ([README](16-langgraph-advanced/01-send-map-reduce/README.md))
- [ ] 🎯 Challenge `16-01`: Dynamic N-File Security + Complexity Audit Map-Reduce ([CHALLENGE.md](16-langgraph-advanced/01-send-map-reduce/CHALLENGE.md))
- [x] `16-langgraph-advanced/02-command-routing-and-handoffs/` — `Command(goto=..., update=...)` & `Command(graph=Command.PARENT)` · *Domain: Supply-Chain Logistics Swarm* ([README](16-langgraph-advanced/02-command-routing-and-handoffs/README.md))
- [ ] 🎯 Challenge `16-02`: Inventory ↔ Carrier ↔ Customs Handoff with Escalation ([CHALLENGE.md](16-langgraph-advanced/02-command-routing-and-handoffs/CHALLENGE.md))
- [x] `16-langgraph-advanced/03-subgraphs-and-composition/` — Nested `StateGraph`s, private vs shared schemas, `checkpointer=True` · *Domain: Financial Due-Diligence Pipeline* ([README](16-langgraph-advanced/03-subgraphs-and-composition/README.md))
- [ ] 🎯 Challenge `16-03`: Stateful Subgraph Wrapping a Multi-Turn Risk Subagent ([CHALLENGE.md](16-langgraph-advanced/03-subgraphs-and-composition/CHALLENGE.md))
- [x] `16-langgraph-advanced/04-functional-api-durable-tasks/` — `@entrypoint` + `@task` crash-safe deterministic replay · *Domain: Invoice & Tax Batch Runner* ([README](16-langgraph-advanced/04-functional-api-durable-tasks/README.md))
- [ ] 🎯 Challenge `16-04`: Kill Mid-Run on Step 2, Resume & Prove Step 1 Side Effect Never Re-Runs ([CHALLENGE.md](16-langgraph-advanced/04-functional-api-durable-tasks/CHALLENGE.md))
- [x] `16-langgraph-advanced/05-remaining-steps-and-guards/` — `RemainingSteps` graceful wrap-up before `recursion_limit` · *Domain: Competitive Market Mapper* ([README](16-langgraph-advanced/05-remaining-steps-and-guards/README.md))
- [ ] 🎯 Challenge `16-05`: Partial-Progress Synthesis Under Tight Step Budget ([CHALLENGE.md](16-langgraph-advanced/05-remaining-steps-and-guards/CHALLENGE.md))

### 17 · DeepAgents (`17-deep-agents/`)
- [x] `17-deep-agents/01-deep-agent-basics-and-todos/` — `create_deep_agent` + `TodoListMiddleware` (`write_todos`) · *Domain: Repo Migration Planner* ([README](17-deep-agents/01-deep-agent-basics-and-todos/README.md))
- [ ] 🎯 Challenge `17-01`: Long-Horizon Plan Adaptation When Mid-Run Tests Fail ([CHALLENGE.md](17-deep-agents/01-deep-agent-basics-and-todos/CHALLENGE.md))
- [x] `17-deep-agents/02-backends-and-virtual-fs/` — `StateBackend`, `FilesystemBackend(virtual_mode=True)`, `StoreBackend`, `CompositeBackend`, VFS tools & `FilesystemPermission` · *Domain: Multi-Repo Refactoring Workspace* ([README](17-deep-agents/02-backends-and-virtual-fs/README.md))
- [ ] 🎯 Challenge `17-02`: Enforce Read-Only `/src/`, Writable `/patches/`, Persistent `/memories/` ([CHALLENGE.md](17-deep-agents/02-backends-and-virtual-fs/CHALLENGE.md))
- [x] `17-deep-agents/03-context-eviction-and-summarization/` — Automatic large tool-result eviction (`/large_tool_results/`) + targeted `grep`/`read_file` · *Domain: Large Log & Dataset Explorer* ([README](17-deep-agents/03-context-eviction-and-summarization/README.md))
- [ ] 🎯 Challenge `17-03`: Process 5× 50KB Log Dumps Without Context Overflow ([CHALLENGE.md](17-deep-agents/03-context-eviction-and-summarization/CHALLENGE.md))
- [x] `17-deep-agents/04-subagents-and-compiled-subagents/` — Isolated vs fork `SubAgent`s + `CompiledSubAgent` · *Domain: Product Spec & Threat-Model Team* ([README](17-deep-agents/04-subagents-and-compiled-subagents/README.md))
- [ ] 🎯 Challenge `17-04`: Combine Declarative SubAgents + Custom LangGraph `CompiledSubAgent` ([CHALLENGE.md](17-deep-agents/04-subagents-and-compiled-subagents/CHALLENGE.md))
- [x] `17-deep-agents/05-skills-and-long-term-memory/` — Progressive-disclosure `SKILL.md` packs + `/memories/` cross-session learning · *Domain: SQL Optimization & Ops Assistant* ([README](17-deep-agents/05-skills-and-long-term-memory/README.md))
- [ ] 🎯 Challenge `17-05`: Build 2 `SKILL.md` Packs & Verify Cross-Session Style Memory ([CHALLENGE.md](17-deep-agents/05-skills-and-long-term-memory/CHALLENGE.md))
- [x] `17-deep-agents/06-hitl-interrupt-on-and-sandboxes/` — Per-tool `interrupt_on` (`approve`/`edit`/`reject`) + local/Docker sandbox `execute` · *Domain: Guarded Autonomous Code Fixer* ([README](17-deep-agents/06-hitl-interrupt-on-and-sandboxes/README.md))
- [ ] 🎯 Challenge `17-06`: Intercept Risky Edit, Modify Args via Human `edit`, and Verify Tests ([CHALLENGE.md](17-deep-agents/06-hitl-interrupt-on-and-sandboxes/CHALLENGE.md))

### 18 · Multimodal, Browser & Serving (`18-multimodal-and-serving/`)
- [x] `18-multimodal-and-serving/01-multimodal-vision-and-pdfs/` — Vision + diagram/chart/invoice structured extraction · *Domain: UI & FinOps Document QA* ([README](18-multimodal-and-serving/01-multimodal-vision-and-pdfs/README.md))
- [ ] 🎯 Challenge `18-01`: Detect Visual Spec Mismatches From Screenshot + JSON Spec ([CHALLENGE.md](18-multimodal-and-serving/01-multimodal-vision-and-pdfs/CHALLENGE.md))
- [x] `18-multimodal-and-serving/02-browser-automation-loop/` — Playwright DOM + screenshot → act → verify loop · *Domain: E2E Web QA* ([README](18-multimodal-and-serving/02-browser-automation-loop/README.md))
- [ ] 🎯 Challenge `18-02`: Multi-Step Local Web Form Automation & Visual Assertion ([CHALLENGE.md](18-multimodal-and-serving/02-browser-automation-loop/CHALLENGE.md))
- [x] `18-multimodal-and-serving/03-fastapi-sse-agent-server/` — FastAPI SSE streaming (`astream_events`) + `POST /threads/{id}/resume` · *Domain: Production Ops API* ([README](18-multimodal-and-serving/03-fastapi-sse-agent-server/README.md))
- [ ] 🎯 Challenge `18-03`: End-to-End Client Pause on `interrupt()` → HTTP Resume → Completion ([CHALLENGE.md](18-multimodal-and-serving/03-fastapi-sse-agent-server/CHALLENGE.md))

---

## Part 4 · Teaching Track Additions (`teaching/`)

- [x] `teaching/concept-cards/T-15-middleware-and-runtime.md` — LangChain v1 Middleware & `ToolRuntime`
- [x] `teaching/concept-cards/T-16-context-engineering.md` — Context Compaction, Eviction & KV Caching
- [x] `teaching/concept-cards/T-17-send-and-command.md` — Dynamic Fan-Out (`Send`) & `Command` Routing
- [x] `teaching/concept-cards/T-18-durable-hitl-and-sagas.md` — `SqliteSaver`, `interrupt()` & Sagas
- [x] `teaching/concept-cards/T-19-subgraphs-and-functional-api.md` — Subgraphs & `@entrypoint` / `@task`
- [x] `teaching/concept-cards/T-20-deep-agents-harness.md` — `write_todos`, Backends & Context Eviction
- [x] `teaching/concept-cards/T-21-skills-and-base-store.md` — `SKILL.md` Progressive Disclosure & `BaseStore`
- [x] `teaching/concept-cards/T-22-hybrid-rag-and-multimodal.md` — BM25 + RRF & Multimodal Loops
- [x] Update [teaching/analogies/agent-analogies-master.md](teaching/analogies/agent-analogies-master.md) & [teaching/study-questions/all-self-checks.md](teaching/study-questions/all-self-checks.md) for `T-15`..`T-22`

---

## Part 5 · Standalone Challenges (`19-challenges/`)

> Details in [19-challenges/README.md](19-challenges/README.md)

- [ ] **Challenge A — Self-Healing Repo Fixer** *(SWE)*
- [ ] **Challenge B — Parallel Multi-Pass PR Reviewer** *(SWE / Security)*
- [ ] **Challenge C — On-Call SRE Incident Detective** *(SRE)*
- [ ] **Challenge D — Crash-Proof Order & Payment Reconciler** *(FinOps)*
- [ ] **Challenge E — The 200KB Context-Bomb Survival Test** *(Data / SQL)*
- [ ] **Challenge F — Automated Red-Team Security Harness** *(Security)*
- [ ] **Challenge G — Adaptive System-Design Interviewer** *(Coaching)*
- [ ] **Challenge H — Visual UI Bug Hunter** *(Browser / Vision)*

---

## Part 6 · Mini Projects (`20-mini-projects/`, 2–5 Day Boss Fights)

> Details in [20-mini-projects/README.md](20-mini-projects/README.md)

- [ ] **MP-1 — Constraint-Based Travel & Event Logistics Planner** *(Logistics)*
- [ ] **MP-2 — MCP Code-Review & Secret-Guard Bot** *(SWE / Security)*
- [ ] **MP-3 — Natural-Language DuckDB/SQL Data Analyst** *(Data)*
- [ ] **MP-4 — Agent Trace & Cost Autopsy CLI** *(Observability / FinOps)*
- [ ] **MP-5 — Durable FinOps Refund & Compliance Desk** *(FinOps / Serving)*
- [ ] **MP-6 — Multimodal Spec-to-E2E-Tests Agent** *(Vision / QA)*

---

## Part 7 · Stand-Out Portfolio Capstones (`21-capstones/`)

> Details in [21-capstones/README.md](21-capstones/README.md)

- [ ] **Capstone 1 — *Forge*: Sandboxed Deep-Coding & Migration Agent** *(SWE)*
- [ ] **Capstone 2 — *Sentinel*: Durable FinOps & SRE Remediation Control Plane** *(FinOps / SRE)*
- [ ] **Capstone 3 — *Chronicle*: Multi-Source Intelligence & Fact-Check Analyst** *(Data / Research)*
- [ ] **Capstone 4 — *Maestro*: Self-Improving Skill-Based Agent Platform** *(Platform / Ops)*
- [ ] **Capstone 5 — *Navigator*: Multimodal Browser & Visual QA Operator** *(Browser / Vision)*
