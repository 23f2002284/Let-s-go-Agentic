# Digest 01: Foundations, LLMs, RAG, Tool Use & Agent Frameworks (`L01`–`L05`)

> **Lectures Covered:** `L01` (*Intro to Agentic Systems*), `L02` (*LLMs for Builders*), `L03` (*RAG*), `L04` (*Tool Use & Function Calling*), `L05` (*Frameworks & Orchestration*)  
> **Code Companion:** `assignments/lecture5-frameworks/` (`DSPy`, `LangGraph`, `Temporal` side-by-side)

---

## L01 · Introduction — What Are Agentic Systems?
- **Core Thesis (*Compound AI Systems*, Zaharia et al. 2024):** Modern reliability comes from composing LLMs with retrievers, deterministic tools, verifiers, and optimizers rather than scaling monolithic weights alone.
- **3 Engineering Axes:** (1) **System** (architecture, scaffold, harness), (2) **Data** (traces, demonstrations, feedback), (3) **Evaluations** (verifiers & optimization signals).
- **Task Completion != Safety Compliance:** Cited `HarnessAudit Bench` and `PrivacyLens` early as motivating examples showing capable agents still fail reliability, long-horizon drift, privacy norms, and multi-agent collusion.

## L02 · LLMs for Builders (176 Slides)
- **Attention & Long-Context Physics:** Softmax self-attention vs. linear attention (`Katharopoulos et al. 2020`, recurrence update rule `S_t`) explaining why long-horizon agent traces spike KV-cache cost (`Prefill` compute vs `Decode` memory bandwidth).
- **Training & Test-Time Scaling:** Domain mid-training (`SWE-smith` synthetic bug-fix rollouts), speculative decoding, **repeated sampling** (*Large Language Monkeys*), **constrained decoding** (grammar masks in `SGLang`), **Context Rot** (`OOLONG`), and **Recursive Language Models (`RLM`)** treating massive prompts as external Python REPL variables.
- **Anthropic *Effective Context Engineering*:** Curating high-signal tokens, JIT context retrieval, compaction, structured note-taking, and sub-agent isolation.

## L03 · Retrieval-Augmented Generation (`RAG`)
- **End-to-End Pipeline:** Chunking tradeoffs → **Contextual Retrieval** (prepending whole-document situating summaries) → **GraphRAG** (community-detected entity graphs) → **HNSW** approximate nearest-neighbor graphs.
- **Retriever Ladder:** Lexical **BM25** (exact IDs/error codes) + **DPR** single-vector bi-encoder + **Hybrid Reciprocal Rank Fusion (RRF)** + **`ColBERT` Late Interaction (`MaxSim`)** (keeping per-token embeddings and computing max cosine similarity per query token across document tokens — dramatically higher precision without full cross-encoder query-time cost!).
- **Adaptive / Agentic RAG:** `CRAG` (evaluator grades retrieval before generation/web fallback), `Self-RAG` (reflection tokens), and `Search-R1` (RL-trained multi-hop search policy). *(Gap covered in `24-01`: `ColBERT` `MaxSim` + `RAPTOR` tree indexing!)*

## L04 · Tool Use & Function Calling
- **Why RAG Saturates & Models Need Tools:** Retrieval saturates after `10–20` chunks (`Lost in the Middle` — Liu et al. 2023) and parametric weights fail deterministic multi-step symbolic/state mutations.
- **How Models Learn Tools:** **Toolformer** (`Schick et al. 2023`, self-supervised API token insertion filtered by loss drop), **Toolken** embeddings, **Gorilla** (`AST sub-tree matching` to catch hallucinated API parameters across thousands of APIs), and **ToolBench** (16k RapidAPI crawl).
- **Protocols & Reliability Metrics:** REST over HTTP → **MCP (`2025-06-18` spec: Host / Client / Server + FastMCP)** → evaluating via **BFCL** vs multi-turn **`τ-bench` (`pass^k` consistency vs `pass@1` coverage)**.
- **Failure Modes:** Wrong/unnecessary tool selection, bad argument units/types, hallucinated endpoints.

## L05 · Frameworks & Orchestration (`lecture5-frameworks`)
- **Harness Tax (`Arena.ai 2026`):** Same base model shows huge benchmark swings across agent scaffolds — engineering the harness often dominates minor weight bumps.
- **Framework Comparison (`tinycal` Calendar Assistant Demo):**
  - **`DSPy`:** Separates **Signatures** (*what* input→output), **Modules** (*how* `ChainOfThought`/`ReAct`), and **Optimizers** (automatic instruction & demo compilation from eval metrics). *(Uncovered locally → `24-03`!)*
  - **`LangGraph`:** Shared typed `State`, explicit nodes & conditional edges for fine-grained control.
  - **`Temporal`:** Durable workflow execution surviving host restarts & timeouts via event replay.
  - **Open-Source Harnesses:** `mini-SWE-agent`, `OpenHands`, and `OpenClaw` (`30-min` heartbeat schedule emitting `NO_REPLY` when nothing requires action).
