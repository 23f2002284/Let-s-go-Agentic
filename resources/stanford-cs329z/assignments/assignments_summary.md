# Stanford CS329Z Assignments, Code & Project Summary

> **Sources Extracted Locally:** [lecture5-frameworks/](lecture5-frameworks/README.md) · [assignment1-harness/](assignment1-harness/README.md) · [assignment2-evals/](assignment2-evals/README.md) · [paper_video.pdf](paper_video.pdf) · [hw2_submissions_index.md](hw2_submissions_index.md)

---

## 1. Lecture 5 Companion Code: `lecture5-frameworks/`
- **What It Teaches:** Live side-by-side comparison of **DSPy** (Signatures, Modules, Optimizers), **LangGraph** (Typed state + conditional nodes), and **Temporal** (Durable crash-proof execution) driving the same `tinycal` calendar assistant.
- **Key Files:** [lecture5.ipynb](lecture5-frameworks/lecture5.ipynb), [llm_cache.py](lecture5-frameworks/llm_cache.py), `tinycal/`, [pyproject.toml](lecture5-frameworks/pyproject.toml) (pins `dspy>=3.4.0`, `langgraph>=1.2`, `temporalio>=1.34.0`).

---

## 2. Homework 1: Build an Agentic Harness (`assignment1-harness/`)
- **Core Rule:** Zero agent frameworks—build every mechanism using raw chat-completion calls + your own Python infrastructure (`cs329z_assignment1_harness.pdf`, 26 pages; plus deterministic + live `pytest -m live` test suites).
- **Part 1 — LLM Workflows & Pipelines:**
  1. Single-call corporate email prioritizer (`priority_gold.json`).
  2. Daily digest synthesizer (`digest_days.json`).
  3. **From-scratch BM25 retriever** over a real email archive (`bm25_queries.json`).
  4. **Multi-hop RAG** question answering over threads (`email_qa.json`).
- **Part 2 — The Cardinal Agent (`cs329z_hw1/cardinal.py`):**
  - Custom tool registry & structured text tool-call protocol (`test_tool_registry.py`, `test_tool_protocol.py`).
  - Document search (`test_search_docs.py`) + OS terminal sandbox (`sandbox.py`, `sandbox_windows.py`, `test_terminal.py`).
  - Session **context compaction** (`test_compaction.py`), cross-session **persistent memory** (`test_memory.py`), interactive HITL approvals/redirections (`test_interactive.py`), **guardrails** (`test_guardrails.py`), and **LLM-persona simulation eval** (`cs329z_hw1/simulation/`, `test_sim_eval.py`).

---

## 3. Homework 2: Evaluate an Agent (`assignment2-evals/` + `hw2_submissions_index.md`)
- **Framework:** `Harbor` (`harbor==0.18.0`) + pinned `mini-swe-agent==2.4.6` (`pinned_agent.py`) + submission structural verifier (`check_submission.py`).
- **Three Required Workstreams:**
  1. Run pinned example tasks across `HumanEval`, `SWE-bench` (`django__django-11099`), and `Terminal-Bench` (`model-extraction-relu-logits`) across 5 attempts each (`MODEL_ATTEMPTS = 5`) and plot failure/trajectory breakdowns (`effort-distribution`, `bash-command-usage`, `failure-recovery`, etc.).
  2. Construct a rigorous original agent evaluation task obeying the **4-Tuple Framework** (*Problem Statement, Environment, Stopping Criteria, Verifier*) with at least 1 deterministic code check + nuanced trajectory verification.
  3. Peer-review 3 classmate evaluation tasks from the 104 submissions cataloged in [hw2_submissions_index.md](hw2_submissions_index.md).

---

## 4. Paper Video (`paper_video.pdf`) & Quarter-Long Project (`project.html`)
- **Paper Video (`Week 8`, 70 pts):** 10–15 minute breakdown + *added value* (live code run, worked counterexample, or mini-experiment beyond reading the paper).
- **Quarter Project (`ICLR` paper + reproducible GitHub repo):**
  - *Milestones:* Proposal (Week 3, 1–2p) → Midpoint Demo & Midway Report (Week 7, 3–4p) → Live Final Demo & 8-page ICLR Paper (Finals Week, weighted heaviest on **Results / Baselines / Error Analysis: 10/25 pts** + **Reproducibility: 5/25 pts** + mandatory Safety/Ethics, Authorship, and transparent **AI-Use Disclosure Statement**).
