# ✅ AI Agent Mastery — TODO Tracker

> Living task list extracted from [MASTER_PLAN.md](../../../.gemini/antigravity-cli/brain/cce8bd9a-d19d-4d78-94e9-3576118d97e2/MASTER_PLAN.md)
> Update this file as you work. Check boxes as you go. Add notes inline.

---

## 🏗️ Repo Setup

- [ ] Initialize public GitHub repo and push existing code
- [ ] Tag current state: `git tag v0.1.0-fundamentals`
- [ ] Create folder structure for Phases 5–8 (see below)
- [ ] Create `teaching/` folder with sub-directories
- [ ] Add `TODOS.md` to `.gitignore` or keep it public — your choice

---

## 🔵 Phase 5 — Depth Unlocks

### 5.1 · RAG (Retrieval-Augmented Generation)
- [ ] `05-rag/01-basic-rag/` — Embed `.txt` files, store in ChromaDB, query with agent
- [ ] `05-rag/02-agentic-rag/` — Agent decides *when* to retrieve vs. answer from memory
- [ ] `05-rag/03-rag-with-reranking/` — Add a cross-encoder reranker for better results
- [ ] Write Concept Card: `teaching/concept-cards/T-11-rag.md`
- [ ] 🎯 Challenge: RAG agent over your own codebase (answers questions about the repo)

### 5.2 · Evaluation & Testing
- [ ] `06-evaluation/01-unit-testing-tools/` — Deterministic pytest tests for each tool
- [ ] `06-evaluation/02-llm-as-judge/` — LLM scores another LLM's output
- [ ] `06-evaluation/03-trajectory-eval/` — Evaluate the full reasoning chain
- [ ] `06-evaluation/04-regression-suite/` — Track quality over time as prompts change
- [ ] Write Concept Card: `teaching/concept-cards/T-12-evaluation.md`
- [ ] 🎯 Challenge: Write 5-case test suite for Quest 2 ReAct agent

### 5.3 · Async Agents & Streaming
- [ ] `07-async/01-async-tool-calls/` — Run 3 tools in parallel with `asyncio.gather`
- [ ] `07-async/02-streaming-agent/` — Stream tokens to terminal as LLM generates
- [ ] `07-async/03-concurrent-subagents/` — Multi-agent workers running in parallel
- [ ] 🎯 Challenge: Convert Quest 7 orchestrator-worker to async, measure speedup

### 5.4 · Observability & Tracing
- [ ] `08-observability/01-langsmith-tracing/` — Add LangSmith to any existing agent
- [ ] `08-observability/02-custom-callbacks/` — Log cost + latency per step
- [ ] `08-observability/03-structured-logging/` — JSON-formatted logs for every run
- [ ] 🎯 Challenge: `CostTrackerCallback` on Quest 5 plan-and-solve agent + `.jsonl` log

### 5.5 · Real Tool Integration
- [ ] `09-real-tools/01-web-search-tool/` — Wrap SerpAPI or Tavily properly
- [ ] `09-real-tools/02-code-execution-tool/` — Safe sandboxed Python execution
- [ ] `09-real-tools/03-file-system-tools/` — Read/write/search files with path validation
- [ ] `09-real-tools/04-mcp-server/` — Build your own MCP server with 2 exposed tools
- [ ] 🎯 Challenge: GitHub Agent — reads README + top 3 py files via API, produces summary

### 5.6 · Agent Security
- [ ] `10-security/01-prompt-injection/` — Demonstrate + defend against prompt injection
- [ ] `10-security/02-input-sanitization/` — Sanitize user input before agent loop
- [ ] `10-security/03-tool-sandboxing/` — Subprocess with resource limits for code tools
- [ ] 🎯 Challenge: 3 injection attacks against Quest 9 HITL agent + 3 fixes documented

---

## 🟣 Phase 6 — Advanced Concepts

### 6.1 · Structured Outputs & Prompt Engineering
- [ ] `11-prompting/01-structured-outputs/` — Agent always returns typed Pydantic objects
- [ ] `11-prompting/02-prompt-templates/` — Jinja2 prompt template system with versioning
- [ ] `11-prompting/03-few-shot-chains/` — Few-shot examples in external `.yaml` files
- [ ] Write Concept Card: `teaching/concept-cards/T-13-prompt-engineering.md`
- [ ] 🎯 Challenge: Refactor all 10 quest prompts into versioned `.yaml` template files

### 6.2 · Advanced Memory Architectures
- [ ] `12-memory/01-summarization-memory/` — Auto-summarize when context > N tokens
- [ ] `12-memory/02-vector-long-term/` — Store facts from conversations in ChromaDB
- [ ] `12-memory/03-episodic-memory/` — Save run summary after each session for future recall
- [ ] 🎯 Challenge: Personal assistant that remembers you across separate Python sessions

### 6.3 · Agent Communication Protocols
- [ ] `13-protocols/01-message-passing/` — Two agents via `asyncio.Queue`
- [ ] `13-protocols/02-mcp-client/` — Agent connects to local MCP server as tool provider
- [ ] Read: MCP Protocol Spec (https://modelcontextprotocol.io/)

### 6.4 · Cost Optimization
- [ ] `14-cost/01-model-router/` — Route to `gemini-flash` or `gemini-pro` by complexity
- [ ] `14-cost/02-semantic-cache/` — Cache responses for semantically similar queries
- [ ] 🎯 Challenge: Model router on orchestrator-worker, measure cost on 10 runs

---

## 🔴 Phase 7 — Real Work

### 7.1 · Challenge Quest Bank (Standalone Challenges)
- [ ] 🧩 **Challenge A — The Debugger** (extend Quest 6 reflection agent with `parse_traceback`)
- [ ] 🧩 **Challenge B — The Research Synthesizer** (3 paper URLs → synthesis)
- [ ] 🧩 **Challenge C — The PR Reviewer** (GitHub diff → structured review)
- [ ] 🧩 **Challenge D — The Meeting Minutes Agent** (transcript → decisions + action items)
- [ ] 🧩 **Challenge E — The Autonomous Fixer** (broken project → iterative fix loop)
- [ ] 🧩 **Challenge F — The Interview Coach** (AI interviewer with scoring)

### 7.2 · Mini Projects
- [ ] **MP-1:** CLI Research Agent (RAG + Async + Streaming)
- [ ] **MP-2:** Code Review Bot (GitHub webhook + structured review + post as comment)
- [ ] **MP-3:** Study Buddy Agent (PDF → flashcards + quiz, RAG + Memory + Eval)
- [ ] **MP-4:** Daily Standup Bot (GitHub commits + calendar + todos → standup)
- [ ] **MP-5:** Agent Debugger (logs → diagnosis + fix suggestion)

### 7.3 · Open-Source Contributions
- [ ] Fork LangChain, find a `good first issue`, submit a docstring/type-hint PR
- [ ] Fork LangGraph, write a missing example in `examples/` folder
- [ ] (Optional) Submit a community cookbook PR to LangChain

---

## ⭐ Phase 8 — Capstone Portfolio

- [ ] **Capstone 1:** Coding Agent (write → execute → fix loop, streaming output)
- [ ] **Capstone 2:** Research Assistant Agent (search → RAG → synthesize → cite)
- [ ] **Capstone 3:** Personal Productivity Agent (calendar + email + priorities)
- [ ] **Capstone 4:** Multi-Agent Debate System (Advocate + Devil's Advocate + Judge)
- [ ] **Capstone 5:** RAG Knowledge Base Agent (chat over your own docs, with tracing)

---

## 🧑‍🏫 Teaching Track

### Concept Cards to Write
- [ ] `T-01-what-is-a-tool.md` ← already drafted in MASTER_PLAN
- [ ] `T-02-react-loop.md`
- [ ] `T-03-memory.md`
- [ ] `T-04-router-agents.md`
- [ ] `T-05-plan-and-solve.md`
- [ ] `T-06-reflection.md`
- [ ] `T-07-orchestrator-worker.md`
- [ ] `T-08-agent-handoffs.md`
- [ ] `T-09-human-in-the-loop.md`
- [ ] `T-10-stateful-graphs.md`
- [ ] `T-11-rag.md`
- [ ] `T-12-evaluation.md`
- [ ] `T-13-prompt-engineering.md`
- [ ] `T-14-security.md`

### Teaching Deliverables
- [ ] Create `teaching/README.md` explaining how to use the teaching track
- [ ] Create `teaching/analogies/agent-analogies-master.md` (all analogies in one place)
- [ ] Create `teaching/study-questions/all-self-checks.md` (all ❓ questions compiled)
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
| 📖 The Teacher — Write a concept card | ☐ | +75 |
| 🌍 OSS Citizen — Merge a PR into LangChain/LangGraph | ☐ | +500 |
| 🧪 Test Lord — Write 10+ unit tests for your tools | ☐ | +150 |
| 🔐 Security Guard — Defend against 1 real prompt injection | ☐ | +200 |
| ⚡ Speed Demon — Parallelize a multi-agent system, measure speedup | ☐ | +100 |
| 🎯 Capstone Master — Complete all 5 capstone projects | ☐ | +2000 |

**Total XP: 0 / 3075**

---

## 🗒️ My Notes & Reflections

> Add your own notes here as you work through each phase. Date them.

---
*Last updated: 2026-11-30*
