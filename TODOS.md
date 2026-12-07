# ✅ AI Agent Mastery — TODO Tracker

> Living task list synced with [CURRICULUM_ROADMAP.md](CURRICULUM_ROADMAP.md) (our full multi-domain LangChain v1+, LangGraph & DeepAgents step-by-step guide).
> Update this file and [CURRICULUM_ROADMAP.md](CURRICULUM_ROADMAP.md) as you check off each lesson, challenge, mini-project, and capstone.

---

## 🏗️ Repo Setup

- [x] Initialize public GitHub repo and push existing code
- [x] Tag current state: `git tag v0.1.0-fundamentals`
- [x] Create folder structure for Phases 5–8 (see below)
- [x] Create `teaching/` folder with sub-directories
- [x] Add `TODOS.md` to `.gitignore` or keep it public — your choice (kept public)

---

## 🔵 Phase 5 — Depth Unlocks

### 5.1 · RAG (Retrieval-Augmented Generation)
- [x] `05-rag/01-basic-rag/` — Embed `.txt` files, store in ChromaDB, query with agent
- [ ] 🎯 Mini-Challenge 5.1: Orphan Chunk & Confidence Gate ([CHALLENGE.md](05-rag/01-basic-rag/CHALLENGE.md))
- [x] `05-rag/02-agentic-rag/` — Agent decides *when* to retrieve vs. answer from memory
- [ ] 🎯 Mini-Challenge 5.2: Multi-Hop Reasoning & Query Rewriting ([CHALLENGE.md](05-rag/02-agentic-rag/CHALLENGE.md))
- [x] `05-rag/03-rag-with-reranking/` — Add a cross-encoder reranker for better results
- [ ] 🎯 Mini-Challenge 5.3: Hybrid Search + Reranker Score Gate ([CHALLENGE.md](05-rag/03-rag-with-reranking/CHALLENGE.md))
- [x] Write Concept Card: `teaching/concept-cards/T-11-rag.md`
- [ ] 🎯 Challenge: RAG agent over your own codebase (answers questions about the repo)

### 5.2 · Evaluation & Testing
- [x] `06-evaluation/01-unit-testing-tools/` — Deterministic pytest tests for each tool
- [ ] 🎯 Mini-Challenge 5.4: Unit-Test Your Legacy Agent Tools ([CHALLENGE.md](06-evaluation/01-unit-testing-tools/CHALLENGE.md))
- [x] `06-evaluation/02-llm-as-judge/` — LLM scores another LLM's output
- [ ] 🎯 Mini-Challenge 5.5: Pairwise Judge & Position-Bias Detector ([CHALLENGE.md](06-evaluation/02-llm-as-judge/CHALLENGE.md))
- [x] `06-evaluation/03-trajectory-eval/` — Evaluate the full reasoning chain
- [ ] 🎯 Mini-Challenge 5.6: 5-Case Trajectory Suite for Quest 2 ([CHALLENGE.md](06-evaluation/03-trajectory-eval/CHALLENGE.md))
- [x] `06-evaluation/04-regression-suite/` — Track quality over time as prompts change
- [ ] 🎯 Mini-Challenge 5.7: CI Gate & Automated Regression Blocker ([CHALLENGE.md](06-evaluation/04-regression-suite/CHALLENGE.md))
- [x] Write Concept Card: `teaching/concept-cards/T-12-evaluation.md`
- [ ] 🎯 Challenge: Write 5-case test suite for Quest 2 ReAct agent

### 5.3 · Async Agents & Streaming
- [x] `07-async/01-async-tool-calls/` — Run 3 tools in parallel with `asyncio.gather`
- [ ] 🎯 Mini-Challenge 5.8: Per-Tool Timeouts & Partial-Result Retry ([CHALLENGE.md](07-async/01-async-tool-calls/CHALLENGE.md))
- [x] `07-async/02-streaming-agent/` — Stream tokens to terminal as LLM generates
- [ ] 🎯 Mini-Challenge 5.9: Streaming Cancel / Timeout & SSE Adapter ([CHALLENGE.md](07-async/02-streaming-agent/CHALLENGE.md))
- [x] `07-async/03-concurrent-subagents/` — Multi-agent workers running in parallel
- [ ] 🎯 Challenge: Convert Quest 7 orchestrator-worker to async, measure speedup ([CHALLENGE.md](07-async/03-concurrent-subagents/CHALLENGE.md))

### 5.4 · Observability & Tracing
- [x] `08-observability/01-langsmith-tracing/` — Add LangSmith to any existing agent
- [ ] 🎯 Mini-Challenge 5.11: Trace-Driven Latency Audit & Secret Redaction ([CHALLENGE.md](08-observability/01-langsmith-tracing/CHALLENGE.md))
- [x] `08-observability/02-custom-callbacks/` — Log cost + latency per step
- [x] `08-observability/03-structured-logging/` — JSON-formatted logs for every run
- [ ] 🎯 Mini-Challenge 5.13: Log-Driven Incident Detective ([CHALLENGE.md](08-observability/03-structured-logging/CHALLENGE.md))
- [ ] 🎯 Challenge: `CostTrackerCallback` on Quest 5 plan-and-solve agent + `.jsonl` log ([CHALLENGE.md](08-observability/02-custom-callbacks/CHALLENGE.md))

### 5.5 · Real Tool Integration
- [x] `09-real-tools/01-web-search-tool/` — Wrap SerpAPI or Tavily properly
- [ ] 🎯 Mini-Challenge 5.14: Multi-Engine Search Fallback & Domain Filter ([CHALLENGE.md](09-real-tools/01-web-search-tool/CHALLENGE.md))
- [x] `09-real-tools/02-code-execution-tool/` — Safe sandboxed Python execution
- [ ] 🎯 Mini-Challenge 5.15: Break Your Own AST Sandbox ([CHALLENGE.md](09-real-tools/02-code-execution-tool/CHALLENGE.md))
- [x] `09-real-tools/03-file-system-tools/` — Read/write/search files with path validation
- [ ] 🎯 Mini-Challenge 5.16: Symlink Escape & Atomic Backup Guard ([CHALLENGE.md](09-real-tools/03-file-system-tools/CHALLENGE.md))
- [x] `09-real-tools/04-mcp-server/` — Build your own MCP server with 2 exposed tools
- [ ] 🎯 Challenge: GitHub Agent — reads README + top 3 py files via API, produces summary ([CHALLENGE.md](09-real-tools/04-mcp-server/CHALLENGE.md))

### 5.6 · Agent Security
- [x] `10-security/01-prompt-injection/` — Demonstrate + defend against prompt injection
- [x] `10-security/02-input-sanitization/` — Sanitize user input before agent loop
- [x] `10-security/03-tool-sandboxing/` — Subprocess with resource limits for code tools
- [ ] 🎯 Challenge: 3 injection attacks against Quest 9 HITL agent + 3 fixes documented ([CHALLENGE.md](10-security/01-prompt-injection/CHALLENGE.md)) (plus [02](10-security/02-input-sanitization/CHALLENGE.md) & [03](10-security/03-tool-sandboxing/CHALLENGE.md))

---

## 🟣 Phase 6 — Advanced Concepts

### 6.1 · Structured Outputs & Prompt Engineering
- [x] `11-prompting/01-structured-outputs/` — Agent always returns typed Pydantic objects ([CHALLENGE.md](11-prompting/01-structured-outputs/CHALLENGE.md))
- [x] `11-prompting/02-prompt-templates/` — Jinja2 prompt template system with versioning
- [x] `11-prompting/03-few-shot-chains/` — Few-shot examples in external `.yaml` files ([CHALLENGE.md](11-prompting/03-few-shot-chains/CHALLENGE.md))
- [x] Write Concept Card: `teaching/concept-cards/T-13-prompt-engineering.md`
- [ ] 🎯 Challenge: Refactor all 10 quest prompts into versioned `.yaml` template files ([CHALLENGE.md](11-prompting/02-prompt-templates/CHALLENGE.md))

### 6.2 · Advanced Memory Architectures
- [x] `12-memory/01-summarization-memory/` — Auto-summarize when context > N tokens ([CHALLENGE.md](12-memory/01-summarization-memory/CHALLENGE.md))
- [x] `12-memory/02-vector-long-term/` — Store facts from conversations in ChromaDB ([CHALLENGE.md](12-memory/02-vector-long-term/CHALLENGE.md))
- [x] `12-memory/03-episodic-memory/` — Save run summary after each session for future recall ([CHALLENGE.md](12-memory/03-episodic-memory/CHALLENGE.md))
- [ ] 🎯 Challenge: Personal assistant that remembers you across separate Python sessions ([CHALLENGE.md](12-memory/02-vector-long-term/CHALLENGE.md))

### 6.3 · Agent Communication Protocols
- [x] `13-protocols/01-message-passing/` — Two agents via `asyncio.Queue` ([CHALLENGE.md](13-protocols/01-message-passing/CHALLENGE.md))
- [x] `13-protocols/02-mcp-client/` — Agent connects to local MCP server as tool provider ([CHALLENGE.md](13-protocols/02-mcp-client/CHALLENGE.md))
- [ ] Read: MCP Protocol Spec (https://modelcontextprotocol.io/)

### 6.4 · Cost Optimization
- [x] `14-cost/01-model-router/` — Route to `gemini-flash` or `gemini-pro` by complexity
- [x] `14-cost/02-semantic-cache/` — Cache responses for semantically similar queries ([CHALLENGE.md](14-cost/02-semantic-cache/CHALLENGE.md))
- [ ] 🎯 Challenge: Model router on orchestrator-worker, measure cost on 10 runs ([CHALLENGE.md](14-cost/01-model-router/CHALLENGE.md))

---

## 🔴 Phase 7 — Real Work & Multi-Domain Tracks (`19`–`21`)

> Detailed briefs, domains, and verification rules live in [CURRICULUM_ROADMAP.md](CURRICULUM_ROADMAP.md).

### 7.1 · Standalone Challenges ([19-challenges/README.md](19-challenges/README.md))
- [ ] 🧩 **Challenge A — Self-Healing Repo Fixer** *(SWE)*
- [ ] 🧩 **Challenge B — Parallel Multi-Pass PR Reviewer** *(SWE / Security)*
- [ ] 🧩 **Challenge C — On-Call SRE Incident Detective** *(SRE)*
- [ ] 🧩 **Challenge D — Crash-Proof Order & Payment Reconciler** *(FinOps)*
- [ ] 🧩 **Challenge E — The 200KB Context-Bomb Survival Test** *(Data / SQL)*
- [ ] 🧩 **Challenge F — Automated Red-Team Security Harness** *(Security)*
- [ ] 🧩 **Challenge G — Adaptive System-Design Interviewer** *(Coaching)*
- [ ] 🧩 **Challenge H — Visual UI Bug Hunter** *(Browser / Vision)*

### 7.2 · Mini Projects ([20-mini-projects/README.md](20-mini-projects/README.md))
- [ ] **MP-1:** Constraint-Based Travel & Event Logistics Planner *(Logistics)*
- [ ] **MP-2:** MCP Code-Review & Secret-Guard Bot *(SWE / Security)*
- [ ] **MP-3:** Natural-Language DuckDB/SQL Data Analyst *(Data)*
- [ ] **MP-4:** Agent Trace & Cost Autopsy CLI *(Observability / FinOps)*
- [ ] **MP-5:** Durable FinOps Refund & Compliance Desk *(FinOps / Serving)*
- [ ] **MP-6:** Multimodal Spec-to-E2E-Tests Agent *(Vision / QA)*

### 7.3 · Open-Source Contributions
- [ ] Fork LangChain, find a `good first issue`, submit a docstring/type-hint PR
- [ ] Fork LangGraph, write a missing example in `examples/` folder
- [ ] (Optional) Submit a community cookbook PR to LangChain

---

## ⭐ Phase 8 — Capstone Portfolio ([21-capstones/README.md](21-capstones/README.md))

- [ ] **Capstone 1 — *Forge*:** Sandboxed Deep-Coding & Migration Agent *(SWE)*
- [ ] **Capstone 2 — *Sentinel*:** Durable FinOps & SRE Remediation Control Plane *(FinOps / SRE)*
- [ ] **Capstone 3 — *Chronicle*:** Multi-Source Intelligence & Fact-Check Analyst *(Data / Research)*
- [ ] **Capstone 4 — *Maestro*:** Self-Improving Skill-Based Agent Platform *(Platform / Ops)*
- [ ] **Capstone 5 — *Navigator*:** Multimodal Browser & Visual QA Operator *(Browser / Vision)*

---

## 🟣 Phase 6.5–6.8 — New Framework Modules (`15`–`18` + `04`/`05`/`07`/`12` Additions)

> Track every individual module, challenge, and `T-15`..`T-22` concept card in [CURRICULUM_ROADMAP.md](CURRICULUM_ROADMAP.md).

- [x] `01`–`04` `README.md` & `CHALLENGE.md` backfill (all 10 Quest modules)
- [x] `04-03` Durable HITL (`SqliteSaver` + `interrupt()`) & `04-04` Idempotency + Sagas
- [x] `05-04` Hybrid BM25 + RRF, `07-04` Streaming Modes, `12-04` LangGraph `BaseStore`
- [x] `15-langchain-v1-harness/` (`01`–`05`: `create_agent`, Middleware, `ToolRuntime`, Compaction, Structured Output)
- [x] `16-langgraph-advanced/` (`01`–`05`: `Send`, `Command`, Subgraphs, Functional API, `RemainingSteps`)
- [x] `17-deep-agents/` (`01`–`06`: `create_deep_agent`, `write_todos`, Backends, Eviction, SubAgents, Skills, `interrupt_on`)
- [x] `18-multimodal-and-serving/` (`01`–`03`: Vision/PDFs, Playwright QA, FastAPI SSE)
- [x] Teaching Cards `T-15` through `T-22`

---

## 🧑‍🏫 Teaching Track

### Concept Cards to Write
- [x] `T-01-what-is-a-tool.md`
- [x] `T-02-react-loop.md`
- [x] `T-03-memory.md`
- [x] `T-04-router-agents.md`
- [x] `T-05-plan-and-solve.md`
- [x] `T-06-reflection.md`
- [x] `T-07-orchestrator-worker.md`
- [x] `T-08-agent-handoffs.md`
- [x] `T-09-human-in-the-loop.md`
- [x] `T-10-stateful-graphs.md`
- [x] `T-11-rag.md`
- [x] `T-12-evaluation.md`
- [x] `T-13-prompt-engineering.md`
- [x] `T-14-security.md`

### Teaching Deliverables
- [x] Create `teaching/README.md` explaining how to use the teaching track
- [x] Create `teaching/analogies/agent-analogies-master.md` (all analogies in one place)
- [x] Create `teaching/study-questions/all-self-checks.md` (all ❓ questions compiled)
- [ ] Record a Loom video for at least 1 concept (no code on screen, analogy only)
- [ ] Run a "quiz session" with your friend using the self-check questions

---

## 📚 Resources to Read / Watch

- [ ] [LangGraph Conceptual Guide](https://langchain-ai.github.io/langgraph/concepts/)
- [ ] [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [ ] [RAG Survey Paper (arXiv)](https://arxiv.org/abs/2312.10997)
- [ ] [RAGAS Eval Framework Docs](https://docs.ragas.io/)
- [ ] [LangSmith Docs](https://docs.smith.langchain.com/)
- [ ] [MCP Protocol Spec](https://modelcontextprotocol.io/)
- [ ] [LangGraph Examples on GitHub](https://github.com/langchain-ai/langgraph/tree/main/examples)
- [ ] [LangChain Cookbooks on GitHub](https://github.com/langchain-ai/langchain/tree/master/cookbook)

---

## 🏆 XP Tracker

| Achievement | Done? | XP |
|---|---|---|
| 🔬 Lab Rat — Break your own agent on purpose | ☐ | +50 |
| 📖 The Teacher — Write a concept card | ✅ | +75 |
| 🌍 OSS Citizen — Merge a PR into LangChain/LangGraph | ☐ | +500 |
| 🧪 Test Lord — Write 10+ unit tests for your tools | ✅ | +150 |
| 🔐 Security Guard — Defend against 1 real prompt injection | ✅ | +200 |
| ⚡ Speed Demon — Parallelize a multi-agent system, measure speedup | ✅ | +100 |
| 🎯 Capstone Master — Complete all 5 capstone projects | ☐ | +2000 |

**Total XP: 525 / 3075**

---

## 🗒️ My Notes & Reflections

> Add your own notes here as you work through each phase. Date them.

---
*Last updated: 2026-12-01*
