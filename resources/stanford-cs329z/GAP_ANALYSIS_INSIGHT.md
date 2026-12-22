# Stanford CS329Z (Fall 2026) vs. Local Curriculum — Gap Analysis & Engineering Insight

> **Scope & Sources:** Cross-audits all **19 CS329Z lectures** (`L01`–`L19`), **17 slide decks** (`slides/`, gitignored PDFs), **19 full YouTube lecture transcripts** (`L01`–`L19`, [transcripts/](transcripts/)), **38 arXiv abstracts** ([arxiv_abstracts_catalog.md](readings/arxiv_abstracts_catalog.md)), **19 engineering blogs/specs** ([blogs_specs_and_additional_readings.md](readings/blogs_specs_and_additional_readings.md)), **reconstructed `L14` & `L16`** ([missing_slides_L14_L16.md](readings/missing_slides_L14_L16.md)), **5 module digests** ([digests/](digests/)), **3 starter repositories** + **`paper_video.pdf`** ([assignments/](assignments/assignments_summary.md)), and **104 `hw2-submissions` tasks** ([hw2_submissions_index.md](assignments/hw2_submissions_index.md)) against our existing **75 lessons (`01`–`23`)** and **28 Concept Cards (`T-01`–`T-28`)**.

---

## 1. Executive Synthesis: How Stanford CS329Z Complements Our Existing Stack

Our `01`–`23` curriculum (previously expanded with LangChain v1+ middleware, LangGraph advanced internals, DeepAgents, and CMU 11-768 post-training/RL systems) already covers single-agent loops, durable `SqliteSaver` HITL, Hybrid BM25+RRF RAG, CRAG/Self-RAG, Playwright/FastAPI serving, `pass^k`, `Docent`/`Hodoscope`, `RLM`, and `Dr. GRPO`.

Auditing Stanford CS329Z surfaced **six high-leverage gaps** where CS329Z goes deeper or introduces distinct architectures absent from `01`–`23`:

| CS329Z Lecture(s) | Core CS329Z Concept | Status in `01`–`23` | Phase 10 Destination |
|---|---|---|---|
| **L03** | **`ColBERT` (`MaxSim` Late Interaction)** & **`RAPTOR`** Recursive Abstractive Tree Indexing | **Missing** (`05` has DPR, Cross-Encoder & BM25+RRF only) | [`24-01`](../../24-cs329z-additions/01-colbert-and-raptor-rag/README.md) (`Step 76`) |
| **L06, L08** | **`ReWOO`** Placeholder DAG Planning (`#E1`), **`MAST` 14-Mode Failure Taxonomy** & Multi-Agent Scaling Laws | **Missing** (`02`/`03` cover ReAct, Plan-Solve, Orchestrator, Handoffs) | [`24-02`](../../24-cs329z-additions/02-rewoo-and-mast-scaling/README.md) (`Step 77`) |
| **L05, L09, `L5 Code`** | **Declarative Prompt Compilation (`dspy`)**, `BootstrapFewShot`, `MIPROv2` & **`GEPA` Reflective Prompt Evolution** | **Missing** (`11` only has manual Jinja & static YAML few-shots) | [`24-03`](../../24-cs329z-additions/03-dspy-and-gepa-optimization/README.md) (`Step 78`) |
| **L11, L12, L13, L15, `HW2`** | **Data Flywheels**, **`4-Tuple` Benchmark Specs**, **Criteria Drift (`EvalGen`)**, **`tinyBenchmarks`** & **`AutoLibra`/`AutoMetrics`** | **Missing** (`06` covers unit tests, static judges, `pass^k`, mutants) | [`24-04`](../../24-cs329z-additions/04-data-flywheels-validators-and-autolibra/README.md) (`Step 79`) |
| **L17** | **Contextual Integrity (`PrivacyLens` 5-Tuple)**, **Agentic Deanonymization** & Risk Simulation | **Missing** (`10`/`15-02` only check regex PII, injections & sandboxes) | [`24-05`](../../24-cs329z-additions/05-contextual-integrity-and-privacy/README.md) (`Step 80`) |
| **L07, L18 ACI, L19** | **`Generative Agents` Memory Stream**, **`MemGPT` OS Paging**, **`GUM` General User Models** & **Proactive Interruption Timing** | **Missing** (`01`–`23` agents are strictly reactive + static stores) | [`24-06`](../../24-cs329z-additions/06-proactive-agents-and-gum-memory/README.md) (`Step 81`) |

---

## 2. Lecture-by-Lecture Coverage Matrix (`L01`–`L19`)

| Lecture | Topic | Local Mapping (`01`–`23`) | Verdict & Gap Notes |
|---|---|---|---|
| **L01** | Compound AI Systems & Anatomy | `01-01`–`01-03`, `15-01` | Covered; CS329Z emphasizes Data + System + Eval triad (`24-04`). |
| **L02** | LLMs for Builders (Attention, Context Rot, Constrained Decode, `RLM`) | `15-04`, `15-05`, `22-01` | Well covered (`RLM` & KV prefix layout in `15-04`, `22-01`). |
| **L03** | RAG (`BM25`, `DPR`, `RRF`, **`ColBERT`**, **`RAPTOR`**, `CRAG`, `Self-RAG`) | `05-01`–`05-06` | **`ColBERT` `MaxSim` & `RAPTOR` missing** → **`24-01`**. |
| **L04** | Tool Use (`Toolformer`, `Gorilla`, `MCP`, `BFCL`, `pass^k`) | `01-01`, `06-05`, `09-04`, `09-06` | Well covered across `01`, `06-05`, and `09-06`. |
| **L05** | Frameworks (`DSPy`, `LangGraph`, `Temporal`, `HarnessTax`, `OpenClaw`) | `04-02`, `16-01`–`16-06` | LangGraph deeply covered; **`DSPy` signatures/optimizers missing** → **`24-03`**. |
| **L06** | Agent Design Patterns (`ReAct`, `Reflexion`, `CodeAct`, **`ReWOO`**, `Pi`) | `01-02`, `02-01`–`02-03`, `09-05` | **`ReWOO` decoupled placeholder planning missing** → **`24-02`**. |
| **L07** | Memory Architectures (`CoALA`, **`MemGPT`**, **`Generative Agents`**, `A-Mem`) | `12-01`–`12-05`, `17-05` | Has summarization, Chroma, `BaseStore`, `Mem0`; **`Generative Agents` stream & `MemGPT` paging missing** → **`24-06`**. |
| **L08** | Multi-Agent Systems (`Orchestrator`, `Handoffs`, `A2A`, **`MAST`**, **Scaling**) | `03-01`, `03-02`, `13-01`, `16-02` | **`MAST` 14 failure modes & MAS scaling overhead missing** → **`24-02`**. |
| **L09** | Optimization (`BootstrapFewShot`, `MIPROv2`, **`GEPA`**, `GRPO`, `DGM`) | `23-01` (`GRPO`) | Weight RL covered in `23-01`; **prompt optimization (`DSPy`/`GEPA`/`MIPROv2`) missing** → **`24-03`**. |
| **L10** | Guest: `Terminal-Bench` & `Harbor` (`regrade/rerun/reuse`, verifier confusion matrix) | `06-05` (`Harbor` mutants) | Reinforced cleanly with **`4-Tuple`** specs & `hw2_submissions` in **`24-04`**. |
| **L11** | What Data Do Agents Need? (`Data Flywheels`, `SWE-smith`, Reward Hacking) | `23-01` (RL env hacks) | **Production trace → flywheel curation missing** → **`24-04`**. |
| **L12** | Data Selection & Quality (`SWE-Prime`, `LIMI`, `Verification Horizon`, **Criteria Drift**) | *(none)* | **Criteria drift ("Who Validates the Validators?") & curation missing** → **`24-04`**. |
| **L13** | Evaluation Fundamentals & Benchmark Design (**`4-Tuple`**, **`tinyBenchmarks`**, `Goodhart`) | `06-01`–`06-05` | **Formal `4-Tuple` audit & `tinyBenchmarks` subsetting missing** → **`24-04`**. |
| **L14** | Fireside Chat: Andrew Ng (Empirical traps, judgment vs verifiable, 99.8% trust gate) | — | Transcript archived in `missing_slides_L14_L16.md`. |
| **L15** | LLM-as-Judge Infrastructure (`MT-Bench`, **`AutoMetrics`**, **`AutoLibra`**, `pass^k`) | `06-02`, `06-05` | **`AutoLibra` / `AutoMetrics` metric induction from open feedback missing** → **`24-04`**. |
| **L16** | Guest: `SWE-bench` (Container reproducibility, `2%` signal, `SWE-agent` progression) | `09-05`, `17-02` | Transcript archived in `missing_slides_L14_L16.md`. |
| **L17** | Safety & Guardrails (`STRIDE`, `CaMeL`, **`PrivacyLens`**, **Deanonymization**, CoT Audit) | `10-01`–`10-04`, `15-02` | Injections & `AI Control` covered; **Contextual Integrity 5-tuple & deanonymization missing** → **`24-05`**. |
| **L18** | Coding & Software Agents (`SWE-agent` ACI, `mini-SWE-agent`, `Claude Code`) | `09-05`, `17-01`–`17-06` | Well covered (`mini-SWE-agent` / ACI context engineering highlighted in `24-06`). |
| **L19** | **Proactive Agents** (`GUM`, `Next Action Prediction`, `Coco`, **Mixed-Initiative Timing**) | *(none)* | **100% uncovered** — added as centerpiece of **`24-06` (`Step 81`)**. |
