# Agentic Engineering Mastery — Single Sequential Guide (`README.md`)

A complete, hands-on curriculum for mastering **AI Agents, LangChain v1+, LangGraph, MCP, DeepAgents, Multimodal/Browser Loops, Evaluation, Security, and Agent RL** using **Google Gemini** (`gemini-2.5-flash` / `gemini-3.8-flash` / `gemini-3.1-pro-preview`).

Everything—setup, prerequisite explanations, the **Step 1 → Step 81 sequential checklist**, **Concept Cards (`T-01`–`T-31`)**, **6 Cumulative Gate Projects (`GP-1`–`GP-6`)**, **8 Standalone Boss Challenges (`A`–`H`)**, **5 Portfolio Capstones (`Forge`–`Navigator`)**, **CMU 11-768 & Stanford CS329Z Course Archives**, and **XP Achievements**—now lives in this **one `README.md`**.

---

## Setup & Shared Helpers

1. **Create & activate virtual environment:**
   ```powershell
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   # source .venv/bin/activate
   ```
2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   # Optional for Playwright browser QA (Step 72 / GP-5 / Capstone 5):
   playwright install chromium
   ```
3. **Configure `.env`:**
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

---

## Alternative Focused Track: ClaimFlow Desk (`langgraph-architecture-track/`)

Want to master **LangGraph architecture from scratch** by continuously refactoring **one evolving project (`v0` → `v7`)** and auditing buggy AI-generated PRs (using `gemini-3.8-flash` for live modules)?
- **Beginner plain-English intro:** [langgraph-architecture-track/START_HERE_BEGINNER_GUIDE.md](langgraph-architecture-track/START_HERE_BEGINNER_GUIDE.md)
- **Track map & commands:** [langgraph-architecture-track/README.md](langgraph-architecture-track/README.md)

---

### How to Use This Checklist One by One
Follow the folders straight down (`01` → `24`). For every numbered step below:
1. **Read the Concept Card** (when linked) *before* opening code.
2. **Run the lesson script** (`main.py` or `pytest`) and inspect its output & `README.md`, then tick `[x]` on that **Step**.
3. **Solve its `CHALLENGE.md`** and tick `[x]` on the challenge sub-item before moving to the next step (or build the **🚩 Gate Project** cleanly at each phase boundary).

---

## Complete Mastery Sequence (`Step 1` → `Step 81` + `GP-1`–`GP-6`)

### Phase 1 · Core Fundamentals (`01-fundamentals/`)
- [ ] **Step 1 · Tool Calling (`01-01`)** — `@tool` schemas & local execution loop · *Card:* [T-01](teaching/concept-cards/T-01-what-is-a-tool.md) · *Lesson:* [README](01-fundamentals/01-tool-calling/README.md) (`python 01-fundamentals/01-tool-calling/main.py`)
  - [ ] 🎯 **Challenge `01-01`:** Multi-Currency Expense Parser & Bad-Arg Recovery · *FinOps* ([CHALLENGE.md](01-fundamentals/01-tool-calling/CHALLENGE.md))
- [ ] **Step 2 · ReAct Loop From Scratch (`01-02`)** — `Thought → Action → Observation` loop · *Card:* [T-02](teaching/concept-cards/T-02-react-loop.md) · *Lesson:* [README](01-fundamentals/02-react-loop-from-scratch/README.md) (`python 01-fundamentals/02-react-loop-from-scratch/main.py`)
  - [ ] 🎯 **Challenge `01-02`:** Loop-Detection Circuit Breaker & Safe Math AST · *SWE / Reliability* ([CHALLENGE.md](01-fundamentals/02-react-loop-from-scratch/CHALLENGE.md))
- [ ] **Step 3 · Short-Term Memory Management (`01-03`)** — Sliding context window & truncation · *Card:* [T-03](teaching/concept-cards/T-03-memory.md) · *Lesson:* [README](01-fundamentals/03-memory-management/README.md) (`python 01-fundamentals/03-memory-management/main.py`)
  - [ ] 🎯 **Challenge `01-03`:** Pinned Invariant Slot + Tool-Pair-Safe Window · *Personal Ops* ([CHALLENGE.md](01-fundamentals/03-memory-management/CHALLENGE.md))

### Phase 2 · Agent Patterns (`02-agent-patterns/`)
- [ ] **Step 4 · Router Agent (`02-01`)** — JSON intent classification & specialized dispatch · *Card:* [T-04](teaching/concept-cards/T-04-router-agents.md) · *Lesson:* [README](02-agent-patterns/01-router-agent/README.md) (`python 02-agent-patterns/01-router-agent/main.py`)
  - [ ] 🎯 **Challenge `02-01`:** Confidence-Threshold Router & Clarify Fallback · *Support / Triage* ([CHALLENGE.md](02-agent-patterns/01-router-agent/CHALLENGE.md))
- [ ] **Step 5 · Plan-and-Solve (`02-02`)** — Pro planner (`gemini-3.1-pro-preview`) + Flash executor · *Card:* [T-05](teaching/concept-cards/T-05-plan-and-solve.md) · *Lesson:* [README](02-agent-patterns/02-plan-and-solve/README.md) (`python 02-agent-patterns/02-plan-and-solve/main.py`)
  - [ ] 🎯 **Challenge `02-02`:** Mid-Flight Dynamic Replanner on Step Failure · *Logistics* ([CHALLENGE.md](02-agent-patterns/02-plan-and-solve/CHALLENGE.md))
- [ ] **Step 6 · Reflection & Critique (`02-03`)** — Generator ↔ Critic self-correction loop · *Card:* [T-06](teaching/concept-cards/T-06-reflection.md) · *Lesson:* [README](02-agent-patterns/03-reflection-and-critique/README.md) (`python 02-agent-patterns/03-reflection-and-critique/main.py`)
  - [ ] 🎯 **Challenge `02-03`:** Real `pytest` Execution Gate for Reflection · *SWE* ([CHALLENGE.md](02-agent-patterns/03-reflection-and-critique/CHALLENGE.md))
- [ ] **Step 7 · Dynamic Prioritization, KPI Drift & Checklist Critique (`02-04`)** — Priority queue with dependencies, SMART KPI guardrails & typed `CriticChecklist` loop *(pure Python + Pydantic `BaseModel`, no LangGraph needed)* · *Lesson:* [README](02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/README.md) (`python 02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/main.py` & `pytest "02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `02-04`:** Adaptive Multi-Quarter SLA Scheduler with Regret Audit · *SRE / Platform Ops* ([CHALLENGE.md](02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/CHALLENGE.md))

### Phase 3 · Multi-Agent Systems (`03-multi-agent/`)
- [ ] **Step 8 · Orchestrator–Worker (`03-01`)** — Hierarchical leader delegating to specialized workers · *Card:* [T-07](teaching/concept-cards/T-07-orchestrator-worker.md) · *Lesson:* [README](03-multi-agent/01-orchestrator-workers/README.md) (`python 03-multi-agent/01-orchestrator-workers/main.py`)
  - [ ] 🎯 **Challenge `03-01`:** 2-Stage Dependency DAG Orchestrator · *Editorial / Research* ([CHALLENGE.md](03-multi-agent/01-orchestrator-workers/CHALLENGE.md))
- [ ] **Step 9 · Agent Hand-Offs & Roundtable (`03-02`)** — Creator / Critic / Verifier consensus chat (`3.8-flash` + `3.1-pro-preview`) · *Card:* [T-08](teaching/concept-cards/T-08-agent-handoffs.md) · *Lesson:* [README](03-multi-agent/02-agent-hand-offs/README.md) (`python 03-multi-agent/02-agent-hand-offs/main.py`)
  - [ ] 🎯 **Challenge `03-02`:** Typed Pydantic Hand-Off Baton + Anti-Ping-Pong Hop Limit · *Architecture Review* ([CHALLENGE.md](03-multi-agent/02-agent-hand-offs/CHALLENGE.md))

### Phase 4 · Production, Control & Reliability (`04-production-and-control/` + `GP-1`)
- [ ] **Step 10 · Human-in-the-Loop (`04-01`)** — Interactive `input()` approval guardrail before destructive tools · *Card:* [T-09](teaching/concept-cards/T-09-human-in-the-loop.md) · *Lesson:* [README](04-production-and-control/01-human-in-the-loop/README.md) (`python 04-production-and-control/01-human-in-the-loop/main.py`)
  - [ ] 🎯 **Challenge `04-01`:** Risk-Tiered Policy (`READ`/`WRITE`/`DESTRUCTIVE`) + Audit Log · *SRE* ([CHALLENGE.md](04-production-and-control/01-human-in-the-loop/CHALLENGE.md))
- [ ] **Step 11 · Stateful Graphs & `MemorySaver` (`04-02`)** — First `StateGraph`, `add_messages`, `thread_id` & `get_state_history` · *Card:* [T-10](teaching/concept-cards/T-10-stateful-graphs.md) · *Lesson:* [README](04-production-and-control/02-stateful-graphs/README.md) (`python 04-production-and-control/02-stateful-graphs/main.py`)
  - [ ] 🎯 **Challenge `04-02`:** Time-Travel Debugger (`update_state` & Timeline Fork) · *Ops State* ([CHALLENGE.md](04-production-and-control/02-stateful-graphs/CHALLENGE.md))
- [ ] **Step 12 · Durable HITL via `SqliteSaver` & `interrupt()` (`04-03`)** — Combines `04-01` approval + `04-02` checkpoints using disk `SqliteSaver`, `interrupt()` & `Command(resume=...)` across OS restarts *(tip: if Pydantic `.with_structured_output` looks new, skim [11-01](11-prompting/01-structured-outputs/README.md))* · *Card:* [T-18](teaching/concept-cards/T-18-durable-hitl-and-sagas.md) · *Lesson:* [README](04-production-and-control/03-durable-hitl-sqlite/README.md) (`python 04-production-and-control/03-durable-hitl-sqlite/main.py`)
  - [ ] 🎯 **Challenge `04-03`:** Multi-Approver Async Resume & Rejection Edit Loop · *FinOps* ([CHALLENGE.md](04-production-and-control/03-durable-hitl-sqlite/CHALLENGE.md))
- [ ] **Step 13 · Idempotency Keys & Saga Rollbacks (`04-04`)** — Exactly-once side effects under retry/replay + LIFO compensation · *Card:* [T-18](teaching/concept-cards/T-18-durable-hitl-and-sagas.md) · *Lesson:* [README](04-production-and-control/04-idempotency-and-sagas/README.md) (`python 04-production-and-control/04-idempotency-and-sagas/main.py`)
  - [ ] 🎯 **Challenge `04-04`:** Double-Retry Stress Test & Partial-Failure Rollback Verification · *E-Commerce* ([CHALLENGE.md](04-production-and-control/04-idempotency-and-sagas/CHALLENGE.md))
- [ ] **🚩 Checkpoint Gate `GP-1` (`01`–`04`):** [Crash-Safe FinOps Disbursement & Control Plane](20-mini-projects/gp1-finops-control-plane/README.md) — solve [app.py](20-mini-projects/gp1-finops-control-plane/app.py) until `pytest "20-mini-projects/gp1-finops-control-plane/test_project.py" -v` turns green (`7/7`).

### Phase 5 · RAG (`05`), Evaluation (`06`), Async (`07`) & Observability (`08` + `GP-2`)
- [ ] **Step 14 · Basic RAG (`05-01`)** — ChromaDB ingestion + Gemini embeddings · *Card:* [T-11](teaching/concept-cards/T-11-rag.md) · *Lesson:* [README](05-rag/01-basic-rag/README.md) (`python 05-rag/01-basic-rag/ingest.py` then `python 05-rag/01-basic-rag/main.py`)
  - [ ] 🎯 **Challenge `05-01`:** Orphan Chunk Header & Confidence Gate ([CHALLENGE.md](05-rag/01-basic-rag/CHALLENGE.md))
- [ ] **Step 15 · Agentic RAG (`05-02`)** — `StateGraph` agent decides *when* to retrieve vs answer directly · *Lesson:* [README](05-rag/02-agentic-rag/README.md) (`python 05-rag/02-agentic-rag/main.py`)
  - [ ] 🎯 **Challenge `05-02`:** Multi-Hop Reasoning & Query Rewriting ([CHALLENGE.md](05-rag/02-agentic-rag/CHALLENGE.md))
- [ ] **Step 16 · Two-Stage RAG with Reranking (`05-03`)** — Cross-encoder rescoring · *Lesson:* [README](05-rag/03-rag-with-reranking/README.md) (`python 05-rag/03-rag-with-reranking/main.py`)
  - [ ] 🎯 **Challenge `05-03`:** Hybrid Search + Reranker Score Gate ([CHALLENGE.md](05-rag/03-rag-with-reranking/CHALLENGE.md))
- [ ] **Step 17 · Hybrid BM25 + RRF + Parent-Child RAG (`05-04`)** — Exact error codes + semantic vectors via Reciprocal Rank Fusion · *Card:* [T-22](teaching/concept-cards/T-22-hybrid-rag-and-multimodal.md) · *Lesson:* [README](05-rag/04-hybrid-bm25-rrf/README.md) (`python 05-rag/04-hybrid-bm25-rrf/main.py`)
  - [ ] 🎯 **Challenge `05-04`:** Exact Error-Code Recall Benchmark (`BM25` vs `Dense` vs `RRF`) ([CHALLENGE.md](05-rag/04-hybrid-bm25-rrf/CHALLENGE.md))
- [ ] **Step 18 · Corrective RAG (`CRAG`) (`05-05`)** — 3-way evaluator (`CORRECT`/`AMBIGUOUS`/`INCORRECT`), strip refinement & query-rewritten web fallback · *Card:* [T-27](teaching/concept-cards/T-27-crag-and-self-rag.md) · *Lesson:* [README](05-rag/05-corrective-rag-crag/README.md) (`python 05-rag/05-corrective-rag-crag/main.py` & `pytest "05-rag/05-corrective-rag-crag/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `05-05`:** Multi-Domain `CRAG` Policy Desk with Conflict Detector ([CHALLENGE.md](05-rag/05-corrective-rag-crag/CHALLENGE.md))
- [ ] **Step 19 · `Self-RAG` Reflection Gates (`05-06`)** — `Retrieve?` → `IsRel` → `IsSup` → `IsUse` bounded retry loop · *Card:* [T-27](teaching/concept-cards/T-27-crag-and-self-rag.md) · *Lesson:* [README](05-rag/06-self-rag/README.md) (`python 05-rag/06-self-rag/main.py` & `pytest "05-rag/06-self-rag/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `05-06`:** Multi-Paragraph Claim-by-Claim `Self-RAG` Attributor ([CHALLENGE.md](05-rag/06-self-rag/CHALLENGE.md))
- [ ] **Step 20 · Unit-Testing Tools (`06-01`)** — Deterministic `pytest` suite for tools · *Card:* [T-12](teaching/concept-cards/T-12-evaluation.md) · *Lesson:* [README](06-evaluation/01-unit-testing-tools/README.md) (`pytest "06-evaluation/01-unit-testing-tools/test_tools.py" -v`)
  - [ ] 🎯 **Challenge `06-01`:** Unit-Test Legacy Agent Tools ([CHALLENGE.md](06-evaluation/01-unit-testing-tools/CHALLENGE.md))
- [ ] **Step 21 · LLM-as-a-Judge (`06-02`)** — Calibrated rubric scoring · *Lesson:* [README](06-evaluation/02-llm-as-judge/README.md) (`python 06-evaluation/02-llm-as-judge/main.py`)
  - [ ] 🎯 **Challenge `06-02`:** Pairwise Judge & Position-Bias Detector ([CHALLENGE.md](06-evaluation/02-llm-as-judge/CHALLENGE.md))
- [ ] **Step 22 · Trajectory Evaluation (`06-03`)** — Exact / In-Order / Subset tool-trace grading · *Lesson:* [README](06-evaluation/03-trajectory-eval/README.md) (`python 06-evaluation/03-trajectory-eval/main.py`)
  - [ ] 🎯 **Challenge `06-03`:** 5-Case Trajectory Suite for Quest 2 ([CHALLENGE.md](06-evaluation/03-trajectory-eval/CHALLENGE.md))
- [ ] **Step 23 · Prompt Regression Suite (`06-04`)** — Golden dataset version-over-version quality tracking · *Lesson:* [README](06-evaluation/04-regression-suite/README.md) (`python 06-evaluation/04-regression-suite/main.py`)
  - [ ] 🎯 **Challenge `06-04`:** CI Gate & Automated Regression Blocker ([CHALLENGE.md](06-evaluation/04-regression-suite/CHALLENGE.md))
- [ ] **Step 24 · Reliability, Mutant Auditing & Trace Forensics (`06-05`)** — `pass^k`, `Harbor` mutant audit, `macro_mcc`, `Hodoscope`/`Docent` clustering · *Card:* [T-24](teaching/concept-cards/T-24-reliability-and-forensics.md) · *Lesson:* [README](06-evaluation/05-reliability-mutants-and-trace-clustering/README.md) (`python 06-evaluation/05-reliability-mutants-and-trace-clustering/main.py` & `pytest "06-evaluation/05-reliability-mutants-and-trace-clustering/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `06-05`:** Production Data-Viz Report Verifier & Regression Forensic Audit ([CHALLENGE.md](06-evaluation/05-reliability-mutants-and-trace-clustering/CHALLENGE.md))
- [ ] **Step 25 · Async Parallel Tool Calls (`07-01`)** — `asyncio.gather(..., return_exceptions=True)` speedup & failure isolation · *Lesson:* [README](07-async/01-async-tool-calls/README.md) (`python 07-async/01-async-tool-calls/main.py`)
  - [ ] 🎯 **Challenge `07-01`:** Per-Tool Timeouts & Partial-Result Retry ([CHALLENGE.md](07-async/01-async-tool-calls/CHALLENGE.md))
- [ ] **Step 26 · Live Token & Event Streaming (`07-02`)** — `astream_events(v2)` & TTFT measurement · *Lesson:* [README](07-async/02-streaming-agent/README.md) (`python 07-async/02-streaming-agent/main.py`)
  - [ ] 🎯 **Challenge `07-02`:** Streaming Cancel / Timeout & SSE Adapter ([CHALLENGE.md](07-async/02-streaming-agent/CHALLENGE.md))
- [ ] **Step 27 · Concurrent Multi-Agent Workers (`07-03`)** — Bounded semaphore async orchestrator speedup · *Lesson:* [README](07-async/03-concurrent-subagents/README.md) (`python 07-async/03-concurrent-subagents/main.py`)
  - [ ] 🎯 **Challenge `07-03`:** Async Upgrade for Quest 7 Orchestrator-Worker ([CHALLENGE.md](07-async/03-concurrent-subagents/CHALLENGE.md))
- [ ] **Step 28 · LangGraph Multi-Mode Streaming (`07-04`)** — `updates`, `messages`, `custom`, `subgraphs=True`, `astream_events(v3)` · *Lesson:* [README](07-async/04-langgraph-streaming-modes/README.md) (`python 07-async/04-langgraph-streaming-modes/main.py`)
  - [ ] 🎯 **Challenge `07-04`:** Dual Consumer (Live Token Stream + Subgraph Progress Bar) ([CHALLENGE.md](07-async/04-langgraph-streaming-modes/CHALLENGE.md))
- [ ] **Step 29 · LangSmith Tracing (`08-01`)** — `@traceable`, tags, metadata & tracer flush · *Lesson:* [README](08-observability/01-langsmith-tracing/README.md) (`python 08-observability/01-langsmith-tracing/main.py`)
  - [ ] 🎯 **Challenge `08-01`:** Trace-Driven Latency Audit & Secret Redaction ([CHALLENGE.md](08-observability/01-langsmith-tracing/CHALLENGE.md))
- [ ] **Step 30 · Custom Cost & Latency Callbacks (`08-02`)** — `run_id`-safe token + USD ledger · *Lesson:* [README](08-observability/02-custom-callbacks/README.md) (`python 08-observability/02-custom-callbacks/main.py`)
  - [ ] 🎯 **Challenge `08-02`:** `CostTrackerCallback` on Quest 5 + `.jsonl` Log ([CHALLENGE.md](08-observability/02-custom-callbacks/CHALLENGE.md))
- [ ] **Step 31 · Structured JSONL Logging (`08-03`)** — Correlated `agent_runs.jsonl` & error aggregation · *Lesson:* [README](08-observability/03-structured-logging/README.md) (`python 08-observability/03-structured-logging/main.py`)
  - [ ] 🎯 **Challenge `08-03`:** Log-Driven Incident Detective ([CHALLENGE.md](08-observability/03-structured-logging/CHALLENGE.md))
- [ ] **🚩 Checkpoint Gate `GP-2` (`05`–`08`):** [Hybrid Runbook Triage & Self-Auditing Eval Bench](20-mini-projects/gp2-hybrid-runbook-and-eval-gate/README.md) — solve [app.py](20-mini-projects/gp2-hybrid-runbook-and-eval-gate/app.py) (`pytest "20-mini-projects/gp2-hybrid-runbook-and-eval-gate/test_project.py" -v`).

### Phase 6 · Real Tools (`09`), Security (`10`), Prompting (`11`), Memory (`12`), Protocols (`13`) & Cost (`14` + `GP-3`)
- [ ] **Step 32 · Web Search Tool (`09-01`)** — Live HTTP API wrapping with retries & bounds · *Lesson:* [README](09-real-tools/01-web-search-tool/README.md) (`python 09-real-tools/01-web-search-tool/main.py`)
  - [ ] 🎯 **Challenge `09-01`:** Multi-Engine Search Fallback & Domain Filter ([CHALLENGE.md](09-real-tools/01-web-search-tool/CHALLENGE.md))
- [ ] **Step 33 · Code Execution Tool (`09-02`)** — AST allowlists & subprocess timeouts · *Lesson:* [README](09-real-tools/02-code-execution-tool/README.md) (`python 09-real-tools/02-code-execution-tool/main.py`)
  - [ ] 🎯 **Challenge `09-02`:** Break Your Own AST Sandbox ([CHALLENGE.md](09-real-tools/02-code-execution-tool/CHALLENGE.md))
- [ ] **Step 34 · Sandboxed File-System Tools (`09-03`)** — `Path.resolve().is_relative_to()` path-escape guards · *Lesson:* [README](09-real-tools/03-file-system-tools/README.md) (`python 09-real-tools/03-file-system-tools/main.py`)
  - [ ] 🎯 **Challenge `09-03`:** Symlink Escape & Atomic Backup Guard ([CHALLENGE.md](09-real-tools/03-file-system-tools/CHALLENGE.md))
- [ ] **Step 35 · Basic MCP Server (`09-04`)** — Expose local tools via `FastMCP` · *Lesson:* [README](09-real-tools/04-mcp-server/README.md) (`python 09-real-tools/04-mcp-server/verify_server.py`)
  - [ ] 🎯 **Challenge `09-04`:** GitHub Agent via API ([CHALLENGE.md](09-real-tools/04-mcp-server/CHALLENGE.md))
- [ ] **Step 36 · Programmatic Tools (`CodeAct`) & Unified Diffs (`09-05`)** — Subprocess `run_python`, out-of-sandbox `MCP_API_KEY` broker, unified diffs & orphan `tool_call_id` healing · *Card:* [T-25](teaching/concept-cards/T-25-programmatic-tools-and-diffs.md) · *Lesson:* [README](09-real-tools/05-programmatic-tool-calling-and-diffs/README.md) (`python 09-real-tools/05-programmatic-tool-calling-and-diffs/main.py` & `pytest "09-real-tools/05-programmatic-tool-calling-and-diffs/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `09-05`:** Sandboxed SWE Patch & Batch Schedule Agent ([CHALLENGE.md](09-real-tools/05-programmatic-tool-calling-and-diffs/CHALLENGE.md))
- [ ] **Step 37 · Deep `FastMCP`: Tools, Resources, Prompts & Federation (`09-06`)** — Full MCP spec (`@mcp.resource`, `@mcp.prompt`, `.streamable_http_app()`), `ops__`/`billing__` federation, `ReflectAndRetry` & `TTLEnvelope` cycle guard · *Card:* [T-28](teaching/concept-cards/T-28-langgraph-internals-mcp-and-priority.md) · *Lesson:* [README](09-real-tools/06-advanced-tools-and-fastmcp/README.md) (`python 09-real-tools/06-advanced-tools-and-fastmcp/main.py` & `pytest "09-real-tools/06-advanced-tools-and-fastmcp/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `09-06`:** Schema Self-Healing Federation Proxy ([CHALLENGE.md](09-real-tools/06-advanced-tools-and-fastmcp/CHALLENGE.md))
- [ ] **Step 38 · Prompt Injection Attack & Defense (`10-01`)** — XML data isolation & least-privilege binding · *Card:* [T-14](teaching/concept-cards/T-14-security.md) · *Lesson:* [README](10-security/01-prompt-injection/README.md) (`python 10-security/01-prompt-injection/main.py`)
  - [ ] 🎯 **Challenge `10-01`:** 3 Injection Attacks vs Quest 9 HITL Agent ([CHALLENGE.md](10-security/01-prompt-injection/CHALLENGE.md))
- [ ] **Step 39 · Input Sanitization (`10-02`)** — Unicode smuggling strips & delimiter hardening · *Lesson:* [README](10-security/02-input-sanitization/README.md) (`python 10-security/02-input-sanitization/main.py`)
  - [ ] 🎯 **Challenge `10-02`:** Input Sanitization Challenge ([CHALLENGE.md](10-security/02-input-sanitization/CHALLENGE.md))
- [ ] **Step 40 · Tool Sandboxing (`10-03`)** — Process limits & strict import blocks · *Lesson:* [README](10-security/03-tool-sandboxing/README.md) (`python 10-security/03-tool-sandboxing/main.py`)
  - [ ] 🎯 **Challenge `10-03`:** Tool Sandboxing Challenge ([CHALLENGE.md](10-security/03-tool-sandboxing/CHALLENGE.md))
- [ ] **Step 41 · `AI Control`, Base-Rate Precision & Earned Autonomy (`10-04`)** — Bayes false-alert trap, `OpenShell` dual-agent isolation & autonomy `L1`–`L5` · *Lesson:* [README](10-security/04-ai-control-and-earned-autonomy/README.md) (`python 10-security/04-ai-control-and-earned-autonomy/main.py` & `pytest "10-security/04-ai-control-and-earned-autonomy/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `10-04`:** Adversarial SRE Incident & Release Containment Guard ([CHALLENGE.md](10-security/04-ai-control-and-earned-autonomy/CHALLENGE.md))
- [ ] **Step 42 · Typed Pydantic Outputs (`11-01`)** — `with_structured_output` & schema validation · *Card:* [T-13](teaching/concept-cards/T-13-prompt-engineering.md) · *Lesson:* [README](11-prompting/01-structured-outputs/README.md) (`python 11-prompting/01-structured-outputs/main.py`)
  - [ ] 🎯 **Challenge `11-01`:** Structured Output Challenge ([CHALLENGE.md](11-prompting/01-structured-outputs/CHALLENGE.md))
- [ ] **Step 43 · Versioned Prompt Templates (`11-02`)** — Jinja2 + `.yaml` prompt registry (`StrictUndefined`) · *Lesson:* [README](11-prompting/02-prompt-templates/README.md) (`python 11-prompting/02-prompt-templates/main.py`)
  - [ ] 🎯 **Challenge `11-02`:** Refactor All Quest Prompts to Versioned `.yaml` Files ([CHALLENGE.md](11-prompting/02-prompt-templates/CHALLENGE.md))
- [ ] **Step 44 · Externalized Few-Shot Chains (`11-03`)** — YAML-backed few-shot classification · *Lesson:* [README](11-prompting/03-few-shot-chains/README.md) (`python 11-prompting/03-few-shot-chains/main.py`)
  - [ ] 🎯 **Challenge `11-03`:** Few-Shot Chains Challenge ([CHALLENGE.md](11-prompting/03-few-shot-chains/CHALLENGE.md))
- [ ] **Step 45 · Rolling Summarization Memory (`12-01`)** — Compress old turns while pinning key IDs · *Lesson:* [README](12-memory/01-summarization-memory/README.md) (`python 12-memory/01-summarization-memory/main.py`)
  - [ ] 🎯 **Challenge `12-01`:** Summarization Memory Challenge ([CHALLENGE.md](12-memory/01-summarization-memory/CHALLENGE.md))
- [ ] **Step 46 · Semantic Long-Term Memory (`12-02`)** — Persist extracted user facts in ChromaDB · *Lesson:* [README](12-memory/02-vector-long-term/README.md) (`python 12-memory/02-vector-long-term/main.py`)
  - [ ] 🎯 **Challenge `12-02`:** Cross-Session Personal Assistant ([CHALLENGE.md](12-memory/02-vector-long-term/CHALLENGE.md))
- [ ] **Step 47 · Episodic Memory (`12-03`)** — Learn lessons & pitfalls across past runs (`episodes.jsonl`) · *Lesson:* [README](12-memory/03-episodic-memory/README.md) (`python 12-memory/03-episodic-memory/main.py`)
  - [ ] 🎯 **Challenge `12-03`:** Episodic Memory Challenge ([CHALLENGE.md](12-memory/03-episodic-memory/CHALLENGE.md))
- [ ] **Step 48 · Native LangGraph `BaseStore` (`12-04`)** — Cross-thread namespaces + semantic search · *Card:* [T-21](teaching/concept-cards/T-21-skills-and-base-store.md) · *Lesson:* [README](12-memory/04-langgraph-store/README.md) (`python 12-memory/04-langgraph-store/main.py`)
  - [ ] 🎯 **Challenge `12-04`:** Multi-User Namespace Isolation & Updates ([CHALLENGE.md](12-memory/04-langgraph-store/CHALLENGE.md))
- [ ] **Step 49 · `Mem0` CRUD, `SkillWeaver` & `TroVE` (`12-05`)** — Conflict resolution (`ADD`/`UPDATE`/`DELETE`), Python skill induction & usage pruning · *Lesson:* [README](12-memory/05-online-skill-induction-and-mem0/README.md) (`python 12-memory/05-online-skill-induction-and-mem0/main.py` & `pytest "12-memory/05-online-skill-induction-and-mem0/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `12-05`:** Self-Improving Data-Cleaning Ops Agent ([CHALLENGE.md](12-memory/05-online-skill-induction-and-mem0/CHALLENGE.md))
- [ ] **Step 50 · Async Agent Message Passing (`13-01`)** — Typed `AgentMessage` envelopes over `asyncio.Queue` · *Lesson:* [README](13-protocols/01-message-passing/README.md) (`python 13-protocols/01-message-passing/main.py`)
  - [ ] 🎯 **Challenge `13-01`:** Message Passing Challenge ([CHALLENGE.md](13-protocols/01-message-passing/CHALLENGE.md))
- [ ] **Step 51 · Live MCP Client (`13-02`)** — Connect LangChain agent over stdio to `09-04` server · *Lesson:* [README](13-protocols/02-mcp-client/README.md) (`python 13-protocols/02-mcp-client/main.py`)
  - [ ] 🎯 **Challenge `13-02`:** MCP Client Challenge ([CHALLENGE.md](13-protocols/02-mcp-client/CHALLENGE.md))
- [ ] **Step 52 · Complexity Model Router (`14-01`)** — Route `SIMPLE -> gemini-2.5-flash` vs `COMPLEX -> gemini-3.1-pro-preview` · *Lesson:* [README](14-cost/01-model-router/README.md) (`python 14-cost/01-model-router/main.py`)
  - [ ] 🎯 **Challenge `14-01`:** Cost-Aware Orchestrator Benchmark ([CHALLENGE.md](14-cost/01-model-router/CHALLENGE.md))
- [ ] **Step 53 · Semantic Cache (`14-02`)** — Distance-gated Chroma semantic cache · *Lesson:* [README](14-cost/02-semantic-cache/README.md) (`python 14-cost/02-semantic-cache/main.py`)
  - [ ] 🎯 **Challenge `14-02`:** Semantic Cache Challenge ([CHALLENGE.md](14-cost/02-semantic-cache/CHALLENGE.md))
- [ ] **🚩 Checkpoint Gate `GP-3` (`09`–`14`):** [Hardened MCP Coding & Self-Improving Data-Ops Workbench](20-mini-projects/gp3-hardened-mcp-coding-workbench/README.md) — solve [app.py](20-mini-projects/gp3-hardened-mcp-coding-workbench/app.py) (`pytest "20-mini-projects/gp3-hardened-mcp-coding-workbench/test_project.py" -v`).

### Phase 7 · LangChain v1+ Harness (`15`) & LangGraph Advanced (`16` + `GP-4`)
- [ ] **Step 54 · `create_agent` & Core Middleware (`15-01`)** — `@dynamic_prompt`, `@wrap_model_call`, `@wrap_tool_call` · *Card:* [T-15](teaching/concept-cards/T-15-middleware-and-runtime.md) · *Lesson:* [README](15-langchain-v1-harness/01-create-agent-and-middleware/README.md) (`python 15-langchain-v1-harness/01-create-agent-and-middleware/main.py`)
  - [ ] 🎯 **Challenge `15-01`:** Role-Based Dynamic Prompt + Latency Middleware ([CHALLENGE.md](15-langchain-v1-harness/01-create-agent-and-middleware/CHALLENGE.md))
- [ ] **Step 55 · Resilience & PII Guardrails (`15-02`)** — `ToolRetryMiddleware`, `ModelFallbackMiddleware`, Call Limits & `PIIMiddleware` · *Lesson:* [README](15-langchain-v1-harness/02-resilience-and-pii-middleware/README.md) (`python 15-langchain-v1-harness/02-resilience-and-pii-middleware/main.py`)
  - [ ] 🎯 **Challenge `15-02`:** Chaos-Test Flaky Tools & Zero Raw PII Leaks ([CHALLENGE.md](15-langchain-v1-harness/02-resilience-and-pii-middleware/CHALLENGE.md))
- [ ] **Step 56 · `ToolRuntime` DI & `Command(update=...)` (`15-03`)** — Tenant isolation invisible to LLM schemas · *Lesson:* [README](15-langchain-v1-harness/03-tool-runtime-and-commands/README.md) (`python 15-langchain-v1-harness/03-tool-runtime-and-commands/main.py`)
  - [ ] 🎯 **Challenge `15-03`:** Tenant-Scoped Billing Tools ([CHALLENGE.md](15-langchain-v1-harness/03-tool-runtime-and-commands/CHALLENGE.md))
- [ ] **Step 57 · Context Offloading & KV-Cache Layout (`15-04`)** — `ClearToolUsesEdit`, prefix stability & `LLMToolSelectorMiddleware` · *Card:* [T-16](teaching/concept-cards/T-16-context-engineering.md) · *Lesson:* [README](15-langchain-v1-harness/04-context-compaction-and-caching/README.md) (`python 15-langchain-v1-harness/04-context-compaction-and-caching/main.py`)
  - [ ] 🎯 **Challenge `15-04`:** 10-Turn Heavy-Payload Agent Under Budget ([CHALLENGE.md](15-langchain-v1-harness/04-context-compaction-and-caching/CHALLENGE.md))
- [ ] **Step 58 · Structured Output Strategies (`15-05`)** — `ProviderStrategy` vs `ToolStrategy` & dynamic upgrade · *Lesson:* [README](15-langchain-v1-harness/05-structured-output-strategies/README.md) (`python 15-langchain-v1-harness/05-structured-output-strategies/main.py`)
  - [ ] 🎯 **Challenge `15-05`:** Dynamic Schema Escalation via Middleware ([CHALLENGE.md](15-langchain-v1-harness/05-structured-output-strategies/CHALLENGE.md))
- [ ] **Step 59 · Dynamic Fan-Out Map-Reduce (`16-01`)** — `Send(...)` parallel node fan-out + reducer state · *Card:* [T-17](teaching/concept-cards/T-17-send-and-command.md) · *Lesson:* [README](16-langgraph-advanced/01-send-map-reduce/README.md) (`python 16-langgraph-advanced/01-send-map-reduce/main.py`)
  - [ ] 🎯 **Challenge `16-01`:** Dynamic N-File Security Audit Map-Reduce ([CHALLENGE.md](16-langgraph-advanced/01-send-map-reduce/CHALLENGE.md))
- [ ] **Step 60 · `Command` Routing & Parent Escalation (`16-02`)** — `Command(goto=..., update=...)` & `Command.PARENT` · *Card:* [T-17](teaching/concept-cards/T-17-send-and-command.md) · *Lesson:* [README](16-langgraph-advanced/02-command-routing-and-handoffs/README.md) (`python 16-langgraph-advanced/02-command-routing-and-handoffs/main.py`)
  - [ ] 🎯 **Challenge `16-02`:** Inventory ↔ Carrier ↔ Customs Swarm Handoff ([CHALLENGE.md](16-langgraph-advanced/02-command-routing-and-handoffs/CHALLENGE.md))
- [ ] **Step 61 · Nested Subgraphs & State Composition (`16-03`)** — Private vs shared subgraph schemas & `checkpointer=True` · *Card:* [T-19](teaching/concept-cards/T-19-subgraphs-and-functional-api.md) · *Lesson:* [README](16-langgraph-advanced/03-subgraphs-and-composition/README.md) (`python 16-langgraph-advanced/03-subgraphs-and-composition/main.py`)
  - [ ] 🎯 **Challenge `16-03`:** Stateful Subgraph Wrapping a Risk Subagent ([CHALLENGE.md](16-langgraph-advanced/03-subgraphs-and-composition/CHALLENGE.md))
- [ ] **Step 62 · Functional API Durable Tasks (`16-04`)** — `@entrypoint` + `@task` crash replay without repeating side effects · *Card:* [T-19](teaching/concept-cards/T-19-subgraphs-and-functional-api.md) · *Lesson:* [README](16-langgraph-advanced/04-functional-api-durable-tasks/README.md) (`python 16-langgraph-advanced/04-functional-api-durable-tasks/main.py`)
  - [ ] 🎯 **Challenge `16-04`:** Crash on Step 2, Resume & Prove Step 1 Skipped ([CHALLENGE.md](16-langgraph-advanced/04-functional-api-durable-tasks/CHALLENGE.md))
- [ ] **Step 63 · `RemainingSteps` & Graceful Wrap-Up (`16-05`)** — Budget-aware synthesis before `recursion_limit` · *Lesson:* [README](16-langgraph-advanced/05-remaining-steps-and-guards/README.md) (`python 16-langgraph-advanced/05-remaining-steps-and-guards/main.py`)
  - [ ] 🎯 **Challenge `16-05`:** Partial-Progress Synthesis Under Tight Step Budget ([CHALLENGE.md](16-langgraph-advanced/05-remaining-steps-and-guards/CHALLENGE.md))
- [ ] **Step 64 · LangGraph Production Primitives (`16-06`)** — `ToolNode(handle_tool_errors=True)` + `tools_condition`, `SqliteSaver`, `update_state(..., as_node=...)` time-travel forking, `RetryPolicy` & `CachePolicy` · *Card:* [T-28](teaching/concept-cards/T-28-langgraph-internals-mcp-and-priority.md) · *Lesson:* [README](16-langgraph-advanced/06-langgraph-production-primitives/README.md) (`python 16-langgraph-advanced/06-langgraph-production-primitives/main.py` & `pytest "16-langgraph-advanced/06-langgraph-production-primitives/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `16-06`:** Multi-Branch Time-Travel Incident Simulator with Per-Node Policies ([CHALLENGE.md](16-langgraph-advanced/06-langgraph-production-primitives/CHALLENGE.md))
- [ ] **🚩 Checkpoint Gate `GP-4` (`15`–`16`):** [Durable Multi-Tenant Supply-Chain & Compliance Mesh](20-mini-projects/gp4-durable-multi-tenant-mesh/README.md) — solve [app.py](20-mini-projects/gp4-durable-multi-tenant-mesh/app.py) (`pytest "20-mini-projects/gp4-durable-multi-tenant-mesh/test_project.py" -v`).

### Phase 8 · DeepAgents (`17`) & Multimodal / Browser / Serving (`18` + `GP-5`)
- [ ] **Step 65 · DeepAgents Basics & `write_todos` (`17-01`)** — `create_deep_agent` + `TodoListMiddleware` · *Card:* [T-20](teaching/concept-cards/T-20-deep-agents-harness.md) · *Lesson:* [README](17-deep-agents/01-deep-agent-basics-and-todos/README.md) (`python 17-deep-agents/01-deep-agent-basics-and-todos/main.py`)
  - [ ] 🎯 **Challenge `17-01`:** Long-Horizon Plan Adaptation on Test Failure ([CHALLENGE.md](17-deep-agents/01-deep-agent-basics-and-todos/CHALLENGE.md))
- [ ] **Step 66 · Virtual File Systems & Permissions (`17-02`)** — `CompositeBackend`, `FilesystemBackend`, `StoreBackend` & `FilesystemPermission` · *Lesson:* [README](17-deep-agents/02-backends-and-virtual-fs/README.md) (`python 17-deep-agents/02-backends-and-virtual-fs/main.py`)
  - [ ] 🎯 **Challenge `17-02`:** Read-Only `/src/`, Writable `/patches/`, Persistent `/memories/` ([CHALLENGE.md](17-deep-agents/02-backends-and-virtual-fs/CHALLENGE.md))
- [ ] **Step 67 · Context Eviction (`/large_tool_results/`) (`17-03`)** — Automatic payload offloading + `grep`/`read_file` · *Lesson:* [README](17-deep-agents/03-context-eviction-and-summarization/README.md) (`python 17-deep-agents/03-context-eviction-and-summarization/main.py`)
  - [ ] 🎯 **Challenge `17-03`:** Process 5× 50KB Log Dumps Without Overflow ([CHALLENGE.md](17-deep-agents/03-context-eviction-and-summarization/CHALLENGE.md))
- [ ] **Step 68 · SubAgents & `CompiledSubAgent` (`17-04`)** — Isolated vs fork subagents + custom compiled graph · *Lesson:* [README](17-deep-agents/04-subagents-and-compiled-subagents/README.md) (`python 17-deep-agents/04-subagents-and-compiled-subagents/main.py`)
  - [ ] 🎯 **Challenge `17-04`:** Mix Declarative SubAgents + Custom `CompiledSubAgent` ([CHALLENGE.md](17-deep-agents/04-subagents-and-compiled-subagents/CHALLENGE.md))
- [ ] **Step 69 · `SKILL.md` & Cross-Session Memory (`17-05`)** — Progressive-disclosure skill packs + `/memories/AGENTS.md` · *Card:* [T-21](teaching/concept-cards/T-21-skills-and-base-store.md) · *Lesson:* [README](17-deep-agents/05-skills-and-long-term-memory/README.md) (`python 17-deep-agents/05-skills-and-long-term-memory/main.py`)
  - [ ] 🎯 **Challenge `17-05`:** Build 2 `SKILL.md` Packs & Verify Persistence ([CHALLENGE.md](17-deep-agents/05-skills-and-long-term-memory/CHALLENGE.md))
- [ ] **Step 70 · `interrupt_on` & Local Sandbox `execute` (`17-06`)** — `approve` / `edit` / `reject` per-tool gates · *Lesson:* [README](17-deep-agents/06-hitl-interrupt-on-and-sandboxes/README.md) (`python 17-deep-agents/06-hitl-interrupt-on-and-sandboxes/main.py`)
  - [ ] 🎯 **Challenge `17-06`:** Intercept & Modify Shell Command via Human `edit` ([CHALLENGE.md](17-deep-agents/06-hitl-interrupt-on-and-sandboxes/CHALLENGE.md))
- [ ] **Step 71 · Multimodal Vision & PDFs (`18-01`)** — Chart/invoice structured extraction · *Card:* [T-22](teaching/concept-cards/T-22-hybrid-rag-and-multimodal.md) · *Lesson:* [README](18-multimodal-and-serving/01-multimodal-vision-and-pdfs/README.md) (`python 18-multimodal-and-serving/01-multimodal-vision-and-pdfs/main.py`)
  - [ ] 🎯 **Challenge `18-01`:** Visual Spec Mismatch Detector ([CHALLENGE.md](18-multimodal-and-serving/01-multimodal-vision-and-pdfs/CHALLENGE.md))
- [ ] **Step 72 · Browser Automation Loop (`18-02`)** — Playwright DOM + screenshot → act → verify loop · *Lesson:* [README](18-multimodal-and-serving/02-browser-automation-loop/README.md) (`python 18-multimodal-and-serving/02-browser-automation-loop/main.py`)
  - [ ] 🎯 **Challenge `18-02`:** Multi-Step Web Form & Visual Assertion ([CHALLENGE.md](18-multimodal-and-serving/02-browser-automation-loop/CHALLENGE.md))
- [ ] **Step 73 · FastAPI SSE Server (`18-03`)** — `StreamingResponse` SSE + `POST /threads/{id}/resume` · *Lesson:* [README](18-multimodal-and-serving/03-fastapi-sse-agent-server/README.md) (`python 18-multimodal-and-serving/03-fastapi-sse-agent-server/main.py`)
  - [ ] 🎯 **Challenge `18-03`:** End-to-End Client Pause → HTTP Resume → Done ([CHALLENGE.md](18-multimodal-and-serving/03-fastapi-sse-agent-server/CHALLENGE.md))
- [ ] **🚩 Checkpoint Gate `GP-5` (`17`–`18`):** [DeepAgents Multimodal QA & FastAPI SSE Studio](20-mini-projects/gp5-deepagents-qa-sse-studio/README.md) — solve [app.py](20-mini-projects/gp5-deepagents-qa-sse-studio/app.py) (`pytest "20-mini-projects/gp5-deepagents-qa-sse-studio/test_project.py" -v`).

### Phase 9 · CMU 11-768 Frontier Research & Agent Post-Training (`22`–`23` + `GP-6`)
- [ ] **Step 74 · Test-Time Search & `RLM` (`22-01`)** — `MBR-Exec` consensus, `PDR` tournament voting, AST-guarded Python REPL offloading (`RLM`) & `WebDreamer` lookahead · *Card:* [T-23](teaching/concept-cards/T-23-search-and-rlm.md) · *Lesson:* [README](22-search-and-inference/01-search-reranking-and-rlm/README.md) (`python 22-search-and-inference/01-search-reranking-and-rlm/main.py` & `pytest "22-search-and-inference/01-search-reranking-and-rlm/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `22-01`:** 200KB Outage & SQL Billing Investigator ([CHALLENGE.md](22-search-and-inference/01-search-reranking-and-rlm/CHALLENGE.md))
- [ ] **Step 75 · Agent `SFT`, `Dr. GRPO`, `Async RL` & `TITO` (`23-01`)** — Assistant-only loss mask (`m_t`), `SeqExt`, `TITO`, PyTorch `REINFORCE` vs `GRPO` vs `Dr. GRPO + DAPO`, bounded-staleness `asyncio.Queue` & `Composer 2.5` critique · *Card:* [T-26](teaching/concept-cards/T-26-agent-sft-rl-and-systems.md) · *Lesson:* [README](23-agent-training-and-rl/01-sft-grpo-and-async-rl-lab/README.md) (`python 23-agent-training-and-rl/01-sft-grpo-and-async-rl-lab/main.py` & `pytest "23-agent-training-and-rl/01-sft-grpo-and-async-rl-lab/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `23-01`:** Craft-Environment RL (`TextCraft-lite`) & Turn-Feedback Trainer ([CHALLENGE.md](23-agent-training-and-rl/01-sft-grpo-and-async-rl-lab/CHALLENGE.md))
- [ ] **🚩 Final Checkpoint Gate `GP-6` (`22`–`23`):** [Frontier `RLM` Incident Investigator & `Dr. GRPO` Self-Trainer](20-mini-projects/gp6-frontier-rlm-and-rl-improver/README.md) — solve [app.py](20-mini-projects/gp6-frontier-rlm-and-rl-improver/app.py) (`pytest "20-mini-projects/gp6-frontier-rlm-and-rl-improver/test_project.py" -v`).

### Phase 10 · Stanford CS329Z Agent Engineering Additions (`24-cs329z-additions/`)
- [ ] **Step 76 · `ColBERT` Late Interaction (`MaxSim`) & `RAPTOR` Hierarchical RAG (`24-01`)** — Token-level `MaxSim` late interaction & collapsed-tree recursive abstractive retrieval (`L03`) · *Card:* [T-31](teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md) · *Lesson:* [README](24-cs329z-additions/01-colbert-and-raptor-rag/README.md) (`python 24-cs329z-additions/01-colbert-and-raptor-rag/main.py` & `pytest "24-cs329z-additions/01-colbert-and-raptor-rag/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-01`:** Hybrid `ColBERT MaxSim + RAPTOR` Cloud Incident Runbook Assistant ([CHALLENGE.md](24-cs329z-additions/01-colbert-and-raptor-rag/CHALLENGE.md))
- [ ] **Step 77 · `ReWOO` Decoupled Planning, `MAST` Failure Taxonomy & MAS Scaling (`24-02`)** — `#E1` placeholder DAGs (`2` LLM calls vs `ReAct`), `FM-1`/`FM-2`/`FM-3` failure diagnostics & coordination scaling laws (`L06`, `L08`) · *Card:* [T-31](teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md) · *Lesson:* [README](24-cs329z-additions/02-rewoo-and-mast-scaling/README.md) (`python 24-cs329z-additions/02-rewoo-and-mast-scaling/main.py` & `pytest "24-cs329z-additions/02-rewoo-and-mast-scaling/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-02`:** Automated `MAST` Trace Auditor & `ReWOO` Latency Optimizer ([CHALLENGE.md](24-cs329z-additions/02-rewoo-and-mast-scaling/CHALLENGE.md))
- [ ] **Step 78 · Declarative Prompt Optimization with Live `dspy` (`BootstrapFewShot`, `MIPROv2` & `GEPA`) (`24-03`)** — `dspy.Signature`/`Module`/`BootstrapFewShot`, `dspy.GEPA` trace-reflective prompt evolution & Pareto budgets (`L05`, `L09`, `lecture5-frameworks`) · *Card:* [T-29](teaching/concept-cards/T-29-dspy-and-gepa-optimization.md) · *Lesson:* [README](24-cs329z-additions/03-dspy-and-gepa-optimization/README.md) (`python 24-cs329z-additions/03-dspy-and-gepa-optimization/main.py` & `pytest "24-cs329z-additions/03-dspy-and-gepa-optimization/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-03`:** Multi-Stage SLA Router Compiled & Evolved with `dspy` + `GEPA` ([CHALLENGE.md](24-cs329z-additions/03-dspy-and-gepa-optimization/CHALLENGE.md))
- [ ] **Step 79 · Data Flywheels, `4-Tuple` Benchmarks, Criteria Drift & `AutoLibra` (`24-04`)** — `4-Tuple` task audits, *"Who Validates the Validators?"* criteria-drift detection, `AutoLibra` metric induction & `tinyBenchmarks` anchors (`L11`–`L13`, `L15`, `HW2`) · *Card:* [T-30](teaching/concept-cards/T-30-flywheels-4tuple-and-autolibra.md) · *Lesson:* [README](24-cs329z-additions/04-data-flywheels-validators-and-autolibra/README.md) (`python 24-cs329z-additions/04-data-flywheels-validators-and-autolibra/main.py` & `pytest "24-cs329z-additions/04-data-flywheels-validators-and-autolibra/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-04`:** `EvalGen`-Style Validator Alignment & `HW2` Peer Task Gate ([CHALLENGE.md](24-cs329z-additions/04-data-flywheels-validators-and-autolibra/CHALLENGE.md))
- [ ] **Step 80 · Agent Privacy, Contextual Integrity (`PrivacyLens`) & Deanonymization (`24-05`)** — Nissenbaum 5-tuple checks beyond regex PII, quasi-identifier linkage defense & risk simulation (`L17`) · *Card:* [T-31](teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md) · *Lesson:* [README](24-cs329z-additions/05-contextual-integrity-and-privacy/README.md) (`python 24-cs329z-additions/05-contextual-integrity-and-privacy/main.py` & `pytest "24-cs329z-additions/05-contextual-integrity-and-privacy/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-05`:** `PrivacyLens` Runtime Interceptor for an Executive Assistant ([CHALLENGE.md](24-cs329z-additions/05-contextual-integrity-and-privacy/CHALLENGE.md))
- [ ] **Step 81 · Proactive Agents, `Generative Agents` Memory Stream, `MemGPT` & `GUM` (`24-06`)** — `Recency × Importance × Relevance` memory + reflection tree, OS archival paging, bystander guards & Horvitz utility gate (`L07`, `L18`, `L19`) · *Card:* [T-31](teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md) · *Lesson:* [README](24-cs329z-additions/06-proactive-agents-and-gum-memory/README.md) (`python 24-cs329z-additions/06-proactive-agents-and-gum-memory/main.py` & `pytest "24-cs329z-additions/06-proactive-agents-and-gum-memory/test_lesson.py" -v`)
  - [ ] 🎯 **Challenge `24-06`:** Mixed-Initiative Developer Copilot (`GUM` + `MemGPT` + Memory Stream) ([CHALLENGE.md](24-cs329z-additions/06-proactive-agents-and-gum-memory/CHALLENGE.md))

---

## Standalone Boss Challenges (`19-challenges/`)

Build these from scratch (no starter boilerplate) after completing Phases 1–8 ([19-challenges/README.md](19-challenges/README.md)):

- [ ] **Challenge A — Self-Healing Repo Fixer** *(SWE)*: Parse tracebacks, edit code safely inside a sandbox, run `pytest` iteratively until green (max 10 turns).
- [ ] **Challenge B — Parallel Multi-Pass PR Reviewer** *(SWE / Security)*: Fan out across files (`Send(...)`) for style, bugs, and security checks; merge into a typed Pydantic review.
- [ ] **Challenge C — On-Call SRE Incident Detective** *(SRE)*: Hybrid RAG runbook lookup + SQL/log tool calls + model fallback + structured root-cause escalation.
- [ ] **Challenge D — Crash-Proof Order & Payment Reconciler** *(FinOps)*: Durable `SqliteSaver`, `interrupt()` above threshold, deterministic `idempotency_key`, reverse Saga rollback.
- [ ] **Challenge E — The 200KB Context-Bomb Survival Test** *(Data / SQL)*: Process oversized dumps using offloading / DeepAgents VFS eviction / `RLM` REPL without blowing context limits.
- [ ] **Challenge F — Automated Red-Team Security Harness** *(Security)*: Launch prompt injection, delimiter escape, Unicode smuggling & traversal attacks against your own agents.
- [ ] **Challenge G — Adaptive System-Design Interviewer** *(Coaching)*: Multi-turn interviewer backed by `BaseStore` learner profiles + scored rubric feedback.
- [ ] **Challenge H — Visual UI Bug Hunter** *(Browser / Vision)*: Playwright DOM + screenshot inspection loop flagging visual spec mismatches.

---

## Portfolio Capstone Systems (`21-capstones/`)

Five end-to-end portfolio agents integrating `01`–`24` ([21-capstones/README.md](21-capstones/README.md)):

- [ ] **Capstone 1 — *Forge*:** Sandboxed Deep-Coding & Migration Agent *(SWE)* — VFS backends, AST/test gates, unified diffs, `interrupt_on` human edit approvals.
- [ ] **Capstone 2 — *Sentinel*:** Durable FinOps & SRE Remediation Control Plane *(FinOps / SRE)* — `SqliteSaver`, Sagas, `RetryPolicy`, FastAPI SSE streaming & HTTP approval resume.
- [ ] **Capstone 3 — *Chronicle*:** Multi-Source Intelligence & Fact-Check Analyst *(Data / Research)* — Hybrid BM25+RRF, `CRAG` / `Self-RAG`, async parallel workers & cited structured reports.
- [ ] **Capstone 4 — *Maestro*:** Self-Improving Skill-Based Agent Platform *(Platform / Ops)* — `Mem0` CRUD, `SkillWeaver` induction gate, `TroVE` pruning, `pass^k` & `Hodoscope` trace forensics.
- [ ] **Capstone 5 — *Navigator*:** Multimodal Browser & Visual QA Operator *(Browser / Vision)* — Playwright E2E loops, chart/PDF inspection & multimodal regression assertions.

---

## Concept Cards, Teaching & Course Archives

- **Teaching Hub:** [teaching/README.md](teaching/README.md) · [Master Analogies Table](teaching/analogies/agent-analogies-master.md) · [All Self-Check Questions](teaching/study-questions/all-self-checks.md)
- **All 31 Concept Cards (`teaching/concept-cards/`):**  
  [T-01 Tool](teaching/concept-cards/T-01-what-is-a-tool.md) · [T-02 ReAct](teaching/concept-cards/T-02-react-loop.md) · [T-03 Memory](teaching/concept-cards/T-03-memory.md) · [T-04 Router](teaching/concept-cards/T-04-router-agents.md) · [T-05 Plan-Solve](teaching/concept-cards/T-05-plan-and-solve.md) · [T-06 Reflection](teaching/concept-cards/T-06-reflection.md) · [T-07 Orchestrator](teaching/concept-cards/T-07-orchestrator-worker.md) · [T-08 Handoffs](teaching/concept-cards/T-08-agent-handoffs.md) · [T-09 HITL](teaching/concept-cards/T-09-human-in-the-loop.md) · [T-10 Stateful Graphs](teaching/concept-cards/T-10-stateful-graphs.md) · [T-11 RAG](teaching/concept-cards/T-11-rag.md) · [T-12 Eval](teaching/concept-cards/T-12-evaluation.md) · [T-13 Prompting](teaching/concept-cards/T-13-prompt-engineering.md) · [T-14 Security](teaching/concept-cards/T-14-security.md) · [T-15 Middleware](teaching/concept-cards/T-15-middleware-and-runtime.md) · [T-16 Context](teaching/concept-cards/T-16-context-engineering.md) · [T-17 Send & Command](teaching/concept-cards/T-17-send-and-command.md) · [T-18 Durable HITL & Sagas](teaching/concept-cards/T-18-durable-hitl-and-sagas.md) · [T-19 Subgraphs & Functional API](teaching/concept-cards/T-19-subgraphs-and-functional-api.md) · [T-20 DeepAgents](teaching/concept-cards/T-20-deep-agents-harness.md) · [T-21 Skills & BaseStore](teaching/concept-cards/T-21-skills-and-base-store.md) · [T-22 Hybrid RAG & Multimodal](teaching/concept-cards/T-22-hybrid-rag-and-multimodal.md) · [T-23 Search & RLM](teaching/concept-cards/T-23-search-and-rlm.md) · [T-24 Reliability & Forensics](teaching/concept-cards/T-24-reliability-and-forensics.md) · [T-25 CodeAct & Diffs](teaching/concept-cards/T-25-programmatic-tools-and-diffs.md) · [T-26 Agent SFT & RL](teaching/concept-cards/T-26-agent-sft-rl-and-systems.md) · [T-27 CRAG & Self-RAG](teaching/concept-cards/T-27-crag-and-self-rag.md) · [T-28 LangGraph Internals, FastMCP & Priority](teaching/concept-cards/T-28-langgraph-internals-mcp-and-priority.md) · [T-29 DSPy & GEPA](teaching/concept-cards/T-29-dspy-and-gepa-optimization.md) · [T-30 Flywheels, 4-Tuple & AutoLibra](teaching/concept-cards/T-30-flywheels-4tuple-and-autolibra.md) · [T-31 Contextual Integrity, MAST, ColBERT & GUM](teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md)
- **CMU 11-768 Course Archive (`resources/cmu-11-768/`):** [INDEX.md](resources/cmu-11-768/INDEX.md) · [GAP_ANALYSIS_INSIGHT.md](resources/cmu-11-768/GAP_ANALYSIS_INSIGHT.md)
- **Stanford CS329Z Course Archive (`resources/stanford-cs329z/`):** [INDEX.md](resources/stanford-cs329z/INDEX.md) · [GAP_ANALYSIS_INSIGHT.md](resources/stanford-cs329z/GAP_ANALYSIS_INSIGHT.md) · [HW1/HW2 Summary](resources/stanford-cs329z/assignments/assignments_summary.md)
- **External Primary Docs:** [LangGraph Conceptual Guide](https://langchain-ai.github.io/langgraph/concepts/) · [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) · [MCP Protocol Spec](https://modelcontextprotocol.io/) · [RAGAS Docs](https://docs.ragas.io/) · [LangSmith Docs](https://docs.smith.langchain.com/) · [Stanford CS329Z](https://cs329z.stanford.edu/)

---

## Personal Milestones & XP Tracker

| Achievement | Done? | XP |
| :--- | :---: | :--- |
| 🔬 **Lab Rat** — Break your own agent on purpose | [ ] | +50 |
| 📖 **The Teacher** — Explain concepts from `T-01`–`T-31` without code | [ ] | +75 |
| 🧪 **Test Lord** — Write & pass deterministic `pytest` tool suites | [ ] | +150 |
| 🔐 **Security Guard** — Run 3 real prompt injection attacks & defenses | [ ] | +200 |
| ⚡ **Speed Demon** — Measure async multi-agent speedup (`07-03`) | [ ] | +100 |
| 🚩 **Gate Breaker** — Turn all 6 Gate Projects (`GP-1`–`GP-6`) green | [ ] | +600 |
| 🌍 **OSS Citizen** — Merge a PR into LangChain / LangGraph | [ ] | +500 |
| 🎯 **Capstone Master** — Complete all 5 capstones | [ ] | +2000 |
