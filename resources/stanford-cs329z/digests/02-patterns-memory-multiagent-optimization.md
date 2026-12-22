# Digest 02: Design Patterns, Memory, Multi-Agent Systems & Optimization (`L06`–`L09`)

> **Lectures Covered:** `L06` (*Agent Design Patterns & Scaffolds*), `L07` (*Agent Memory Architectures*), `L08` (*Multi-Agent Systems*), `L09` (*Optimization*)

---

## L06 · Agent Design Patterns & Scaffolds (86 Slides)
- **Workflows vs. Agents (*Anthropic Building Effective Agents*):** 5 composable workflow primitives (Prompt Chaining, Routing, Parallelization, Orchestrator-Workers, Evaluator-Optimizer) composed into systems like `STORM` and `Archon`.
- **Reasoning & Acting Patterns:**
  - `ReAct`: Interleaved `Thought → Action → Observation`.
  - `Reflexion`: Verbal RL storing self-critiques of failed trajectories into episodic hints (noting *Limitations of Self-Reflection* without external ground-truth feedback).
  - `CodeAct`: Executable Python actions instead of one-JSON-per-tool turns.
  - **`ReWOO` (*Reasoning WithOut Observation*, Xu et al. 2023):** Plans the **entire dependency DAG** (`#E1 = Search[...]`, `#E2 = Calc[#E1]`) in **one LLM call**, executes tools deterministically (and in parallel when independent), then synthesizes in one final LLM call — cutting tokens and sequential round-trips! *(Uncovered locally → `24-02`!)*
- **Context Patterns & `Pi` Harness Case Study:** Persistent Event Log (truth source) → LLM input projection, offloading, compaction, observation masking, context isolation, and progressive disclosure via `Pi` harness conventions.

## L07 · Agent Memory Architectures (103 Slides)
- **`CoALA` Taxonomy (*Sumers et al. 2024*):** Working memory vs. Long-term **Episodic** (past runs/experience), **Semantic** (world/user facts), and **Procedural** (executable skills/code/`Voyager`/`AWM` workflows + system prompt weights).
- **Four Architectural Patterns:**
  1. **Skill Libraries:** `Voyager` code skills, `AWM` induced web workflows (and `Cao et al. 2026` warning that static workflows break under UI/API drift).
  2. **OS-Tiered Paging (`MemGPT`):** Working RAM context vs. external **Recall Storage** (chronological logs) and **Archival Storage** (vector DB), with self-directed function calls paging data in/out.
  3. **Memory Stream + Reflection (`Generative Agents`, Park et al. 2023):** Score every memory retrieval by **`Recency × Importance × Relevance`**, plus periodic higher-level **Reflection** insights triggered when cumulative importance crosses a threshold.
  4. **Agentic Consolidation (`A-Mem`) & Sleep-Time Compute:** Dedicated memory-manager agent linking notes + offline consolidation between sessions.
- **Benchmarks (`LoCoMo`, `PersonaMem`, `LongMemEval-v2`, `MemoryArena`):** Memory controllers still struggle on `MemoryArena` interactive trajectories; forgetting, privacy, and over-personalization remain open risks. *(Uncovered locally → `24-06`!)*

## L08 · Multi-Agent Systems (92 Slides)
- **Single vs. Multi-Agent Decision Rule:** Use **single-agent** when shared dense context is tightly coupled; use **multi-agent** when parallelizable subtasks, separate privilege boundaries, or cleanly isolated contexts justify coordination cost (`Towards a Science of Scaling Agent Systems`, Kim et al. 2025).
- **Orchestration & Protocols:** Hierarchical orchestrator, dynamic pruning (`DyLAN`), **Handoff vs. Agent-as-Tool** (`OpenAI Agents SDK`), SOP pipelines (`MetaGPT`), **Agent2Agent (`A2A`)** protocol, `Symphony` issue-tracker orchestration, `G-Memory` multi-agent graph memory, and **`CooperBench`** resource division.
- **`MAST` Failure Taxonomy (*Why Do Multi-Agent LLM Systems Fail?*, Cemri et al. 2025):** Real trace analysis classifying **14 failure modes** across 3 meta-categories:
  - **Specification & System Design** (disobeying role constraints, repeating solved steps, unclear stopping specs)
  - **Inter-Agent Misalignment** (ignoring peer outputs, premature handoff, contradictory reasoning, **incompatible goals**)
  - **Task Verification & Termination** (unverified claims accepted as true, infinite loops, formatting drift). *(Uncovered locally → `24-02`!)*

## L09 · Optimization (125 Slides)
- **Context/Prompt Optimization vs. Weight Optimization:** Optimize prompts when using frontier closed APIs, tiny datasets, or fast iteration; optimize weights when high volume/low latency or domain behavior exceeds context limits.
- **Prompt/Program Optimizers:**
  - **`BootstrapFewShot`:** Collects verified `(input, CoT trace, output)` demonstrations via metric filtering.
  - **`OPRO`:** Prompts an optimizer LLM with `(prompt, score)` history to propose higher-scoring rewrites.
  - **`MIPROv2` (*Opsahl-Ong et al. 2024*):** Program-aware data/trace summary + Bayesian search jointly selecting **grounded instructions × bootstrapped demo sets**.
  - **`GEPA` (*Agrawal et al., ICLR 2026*):** **Genetic-Pareto Reflective Prompt Evolution** — executes trajectories, reflects in natural language over failure traces to mutate targeted prompt modules, and maintains a **Pareto frontier** across tasks/budgets — outperforming RL (`GRPO`) with orders of magnitude fewer rollouts! *(Uncovered locally → `24-03` with live `dspy`!)*
- **Weight & Self-Modifying Optimizers:** `FireAct` (SFT on agent rollouts), `PPO` (4 models) vs `GRPO` (`DeepSeekMath`), **On-Policy Distillation** (dense token feedback from teacher on student's own rollouts), **`Darwin Gödel Machine`**, and `karpathy/autoresearch`.
