# Stanford CS329Z: Engineering AI Agents (Fall 2026) — Complete Course Archive

> **Source:** [https://cs329z.stanford.edu/](https://cs329z.stanford.edu/)  
> **Instructors:** Diyi Yang, Michael Ryan, John Yang (Stanford University)  
> **Local Slides:** `resources/stanford-cs329z/slides/` (`17` PDF decks; gitignored binaries)  
> **Lecture Transcripts:** `resources/stanford-cs329z/transcripts/` (`L01`–`L19` full YouTube captions)  
> **Readings & Reconstructions:** [arxiv_abstracts_catalog.md](readings/arxiv_abstracts_catalog.md) (`38` papers), [blogs_specs_and_additional_readings.md](readings/blogs_specs_and_additional_readings.md) (`19` blogs/specs), [missing_slides_L14_L16.md](readings/missing_slides_L14_L16.md)  
> **Code & Assignments:** [assignments_summary.md](assignments/assignments_summary.md) (`lecture5-frameworks`, `assignment1-harness`, `assignment2-evals`, `paper_video.pdf`, [104 `hw2-submissions` tasks](assignments/hw2_submissions_index.md))  
> **Module Digests:** [01](digests/01-foundations-rag-tools-frameworks.md) · [02](digests/02-patterns-memory-multiagent-optimization.md) · [03](digests/03-data-flywheels-benchmarks-evals.md) · [04](digests/04-privacy-safety-coding-agents.md) · [05](digests/05-proactive-agents-and-guest-lectures.md)  
> **Gap Analysis & Phase 10 Roadmap:** [GAP_ANALYSIS_INSIGHT.md](GAP_ANALYSIS_INSIGHT.md)

---

## Schedule, Slides, Videos, Transcripts & Readings (`L01`–`L19`)

### L01 · Week 1 (Wed Sep 23) — Foundations & Landscape Introduction — What Are Agentic Systems? Course logistics, a brief history of agents, and the anatomy of an agent: LLM core, reasoning, memory, tools, and environment. Compound AI systems and workflows vs. agents, plus the key challenges of reliability, training, safety, and evaluation. Slides Video
- **Slides:** [lecture01.pdf](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf) (`slides/lecture01.pdf`)
- **Recording:** https://youtu.be/DGI4vucR71w · **Transcript:** [transcripts/L01.md](transcripts/L01.md)
- **Readings & Additional Readings:**
  - [Zaharia et al. "The Shift from Models to Compound AI Systems." BAIR Blog (2024).](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/)
  - [Weng. "LLM Powered Autonomous Agents." Lil'Log (2023).](https://lilianweng.github.io/posts/2023-06-23-agent/)
  - [Kapoor et al. "AI Agents That Matter." TMLR (2025).](https://arxiv.org/abs/2407.01502)

### L02 · Week 2 (Mon Sep 28) — LLMs for Builders Language model internals for agent builders: decoding strategies, transformer attention (including linear and hybrid) and context length, the pretraining-to-post-training pipeline, inference and test-time scaling, structured I/O and constrained decoding, and context engineering. Slides Video
- **Slides:** [lecture02.pdf](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf) (`slides/lecture02.pdf`)
- **Recording:** https://youtu.be/Vr1NzH8bT44 · **Transcript:** [transcripts/L02.md](transcripts/L02.md)
- **Readings & Additional Readings:**
  - [Vaswani et al. "Attention Is All You Need." NeurIPS (2017).](https://arxiv.org/abs/1706.03762)
  - [Katharopoulos et al. "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention." ICML (2020).](https://arxiv.org/abs/2006.16236)
  - [Rajasekaran et al. "Effective Context Engineering for AI Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### L03 · Week 2 (Wed Sep 30) — Building Blocks Retrieval-Augmented Generation (RAG) Why retrieval helps, then the RAG pipeline end to end: indexing (chunking, contextual retrieval, RAPTOR, HNSW), retrievers from BM25 and DPR to hybrid search, reranking, and ColBERT, agentic RAG (Self-RAG, Search-R1), and common failure modes. Plus a course project overview. Slides Video
- **Slides:** [lecture03.pdf](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf) (`slides/lecture03.pdf`)
- **Recording:** https://youtu.be/psLc-46GqY0 · **Transcript:** [transcripts/L03.md](transcripts/L03.md)
- **Readings & Additional Readings:**
  - [Lewis et al. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS (2020).](https://arxiv.org/abs/2005.11401)
  - [Karpukhin et al. "Dense Passage Retrieval for Open-Domain Question Answering." EMNLP (2020).](https://arxiv.org/abs/2004.04906)
  - [Khattab & Zaharia. "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT." SIGIR (2020).](https://arxiv.org/abs/2004.12832)

### L04 · Week 3 (Mon Oct 5) — Tool Use & Function Calling Why LLMs need tools and how they learn to use them: Toolformer, scaling to thousands of APIs with Gorilla and ToolLLM, standard interfaces from REST to function calling to MCP, evaluating tool use with BFCL, ToolBench, and τ-bench, and common failure modes. Slides Video
- **Slides:** [lecture04.pdf](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf) (`slides/lecture04.pdf`)
- **Recording:** https://youtu.be/s0S38lz6O7M · **Transcript:** [transcripts/L04.md](transcripts/L04.md)
- **Readings & Additional Readings:**
  - [Schick et al. "Toolformer: Language Models Can Teach Themselves to Use Tools." NeurIPS (2023).](https://arxiv.org/abs/2302.04761)
  - [Patil et al. "Gorilla: Large Language Model Connected with Massive APIs." NeurIPS (2024).](https://arxiv.org/abs/2305.15334)
  - [Model Context Protocol Specification, revision 2025-06-18. modelcontextprotocol.io (2025).](https://modelcontextprotocol.io/specification/2025-06-18)

### L05 · Week 3 (Wed Oct 7) — Frameworks & Agent Design Frameworks & Orchestration The data, system, and evals pillars of agent engineering, with live demos of DSPy (signatures, modules, optimizers) and LangGraph (state, nodes, edges). A tour of open-source agent harnesses (mini-SWE-agent, OpenHands, Pi), durable orchestration with Temporal, observability tooling, and best practices. Slides Video Code
- **Slides:** [lecture05.pdf](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf) (`slides/lecture05.pdf`)
- **Recording:** https://youtu.be/q0Q-Hy8TTps · **Transcript:** [transcripts/L05.md](transcripts/L05.md)
- **Companion Repo:** [https://github.com/cs329z/lecture5-frameworks](https://github.com/cs329z/lecture5-frameworks) (`assignments/lecture5-frameworks/`)
- **Readings & Additional Readings:**
  - [Khattab et al. "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines." ICLR (2024).](https://arxiv.org/abs/2310.03714)
  - [LangChain. "LangGraph Overview." LangChain Docs.](https://docs.langchain.com/oss/python/langgraph/overview)
  - [Arena.ai. "HarnessTax: How Much Does the Harness Matter for Coding Agents?" Arena Blog (2026).](https://arena.ai/blog/coding-agents-harness-tax)

### L06 · Week 4 (Mon Oct 12) — Agent Design Patterns & Scaffolds Workflows vs. agents and the design patterns for each: five composable workflow patterns, reasoning and acting patterns (ReAct, Reflexion, CodeAct, ReWOO), and context-management patterns (event logs, compaction, observation masking, context isolation). Case study of the Pi harness. Slides Video
- **Slides:** [lecture06.pdf](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf) (`slides/lecture06.pdf`)
- **Recording:** https://youtu.be/JC_pLC5EX_w · **Transcript:** [transcripts/L06.md](transcripts/L06.md)
- **Readings & Additional Readings:**
  - [Yao et al. "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR (2023).](https://arxiv.org/abs/2210.03629)
  - [Schluntz & Zhang. "Building Effective AI Agents." Anthropic (2024).](https://www.anthropic.com/engineering/building-effective-agents)
  - [LangChain. "Context Engineering." LangChain Blog (2025).](https://www.langchain.com/blog/context-engineering-for-agents)
  - [Shinn et al. "Reflexion: Language Agents with Verbal Reinforcement Learning." NeurIPS (2023).](https://arxiv.org/abs/2303.11366)
  - [Wang et al. "Executable Code Actions Elicit Better LLM Agents." ICML (2024).](https://arxiv.org/abs/2402.01030)

### L07 · Week 4 (Wed Oct 14) — Memory & Multi-Agent Systems Agent Memory Architectures Why agents need memory and the four types (working, episodic, semantic, procedural). Four architecture patterns: skill libraries, tiered hierarchies like MemGPT, reflective consolidation, and memory maintenance. Memory benchmarks and open problems in forgetting, privacy, and over-personalization. Slides Video
- **Slides:** [lecture07.pdf](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf) (`slides/lecture07.pdf`)
- **Recording:** https://youtu.be/qh5tP6PBZ6U · **Transcript:** [transcripts/L07.md](transcripts/L07.md)
- **Readings & Additional Readings:**
  - [Sumers et al. "Cognitive Architectures for Language Agents." TMLR (2024).](https://arxiv.org/abs/2309.02427)
  - [Packer et al. "MemGPT: Towards LLMs as Operating Systems." arXiv (2023).](https://arxiv.org/abs/2310.08560)
  - [Park et al. "Generative Agents: Interactive Simulacra of Human Behavior." UIST (2023).](https://arxiv.org/abs/2304.03442)

### L08 · Week 5 (Mon Oct 19) — Multi-Agent Systems When to use single vs. multi-agent systems and how to build them: orchestration patterns (orchestrator, swarm, hybrid), communication through handoffs, message boards, and the A2A protocol, and coordination infrastructure (task ledgers, shared memory, worktree isolation). Why multi-agent systems fail. Slides Video
- **Slides:** [lecture08.pdf](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf) (`slides/lecture08.pdf`)
- **Recording:** https://youtu.be/TlX_ft_PQIM · **Transcript:** [transcripts/L08.md](transcripts/L08.md)
- **Readings & Additional Readings:**
  - [Wu et al. "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation." COLM (2024).](https://arxiv.org/abs/2308.08155)
  - [Cemri et al. "Why Do Multi-Agent LLM Systems Fail?" NeurIPS Datasets & Benchmarks (2025).](https://arxiv.org/abs/2503.13657)
  - [Kim et al. "Towards a Science of Scaling Agent Systems." arXiv (2025).](https://arxiv.org/abs/2512.08296)

### L09 · Week 5 (Wed Oct 21) — Optimization Optimization When optimization pays off and how to do it: context optimization (bootstrapped few-shot, MIPROv2, OPRO, TextGrad, GEPA), weight optimization (SFT on agent rollouts, RL with PPO and GRPO, on-policy distillation), agents as optimizers (Darwin Gödel Machine, autoresearch), and when to optimize prompts vs. weights. Slides Video
- **Slides:** [lecture09.pdf](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf) (`slides/lecture09.pdf`)
- **Recording:** https://youtu.be/e_m99aR7_3Q · **Transcript:** [transcripts/L09.md](transcripts/L09.md)
- **Readings & Additional Readings:**
  - [Agrawal et al. "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning." ICLR (2026).](https://arxiv.org/abs/2507.19457)
  - [Opsahl-Ong et al. "Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs." EMNLP (2024).](https://arxiv.org/abs/2406.11695)
  - [Shao et al. "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models." arXiv (2024).](https://arxiv.org/abs/2402.03300)

### L10 · Week 6 (Mon Oct 26) — 📺 Guest Lecture: Terminal-Bench Ryan Marten , Alex Shaw Ryan Marten and Alex Shaw (Laude Institute), co-creators of Terminal-Bench, on benchmarking how well AI agents accomplish real-world tasks in a terminal environment. Slides Video
- **Slides:** [lecture10.pdf](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf) (`slides/lecture10.pdf`)
- **Recording:** https://youtu.be/7GW-9ug2nvw · **Transcript:** [transcripts/L10.md](transcripts/L10.md)
- **Readings & Additional Readings:**
  - [Ryan Marten](https://ryanmarten.com)
  - [Alex Shaw](https://www.alexgshaw.com)
  - [Terminal-Bench project site (leaderboard, tasks, and harness).](https://www.tbench.ai/)
  - [Merrill et al. "Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces." ICLR (2026).](https://arxiv.org/abs/2601.11868)

### L11 · Week 6 (Wed Oct 28) — Data for Agentic Systems What Data Do Agents Need? Traces, demonstrations, and feedback, data for optimization vs. evaluation, data flywheels, synthetic data generation, and collecting data from human-agent interaction. Slides Video
- **Slides:** [lecture11.pdf](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf) (`slides/lecture11.pdf`)
- **Recording:** https://youtu.be/HbgZFwWj4vY · **Transcript:** [transcripts/L11.md](transcripts/L11.md)
- **Readings & Additional Readings:**
  - [Shankar. "Data Flywheels for LLM Applications." (2024).](https://www.sh-reya.com/blog/ai-engineering-flywheel/)
  - [Tan et al. "Large Language Models for Data Annotation and Synthesis: A Survey." EMNLP (2024).](https://aclanthology.org/2024.emnlp-main.54/)

### L12 · Week 7 (Mon Nov 2) — Data Selection & Quality Finding maximally informative data, filtering and selection strategies, tiny-but-targeted benchmarks, annotation practices, quality assessment, and building datasets from agent traces. Slides Video
- **Slides:** [lecture12.pdf](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf) (`slides/lecture12.pdf`)
- **Recording:** https://youtu.be/y2cwbmOy12U · **Transcript:** [transcripts/L12.md](transcripts/L12.md)
- **Readings & Additional Readings:**
  - [Yang et al. "SWE-smith: Scaling Data for Software Engineering Agents." NeurIPS D&B (2025).](https://arxiv.org/abs/2504.21798)
  - [Shankar et al. "Who Validates the Validators? Aligning LLM-Assisted Evaluation with Human Preferences." UIST (2024).](https://arxiv.org/abs/2404.12272)
  - [Zhou et al. "LIMA: Less Is More for Alignment." NeurIPS (2023).](https://arxiv.org/abs/2305.11206)

### L13 · Week 7 (Wed Nov 4) — Evaluation for Agentic Systems Evaluation Fundamentals & Benchmark Design Why evals are hard, the 4-tuple framework (request, environment, stopping criteria, scorer), designing each component, properties of good benchmarks, realistic scaffolding, and reliability dimensions. Slides Video
- **Slides:** [lecture13.pdf](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf) (`slides/lecture13.pdf`)
- **Recording:** https://youtu.be/_iVIugwpiUI · **Transcript:** [transcripts/L13.md](transcripts/L13.md)
- **Readings & Additional Readings:**
  - [Zhu et al. "Establishing Best Practices for Building Rigorous Agentic Benchmarks." (2025).](https://arxiv.org/abs/2507.02825)
  - [Press. "How to Build Good Language Modeling Benchmarks." (2024).](https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/)
  - [Polo et al. "tinyBenchmarks: Evaluating LLMs with Fewer Examples." ICML (2024).](https://arxiv.org/abs/2402.14992)

### L14 · Week 8 (Mon Nov 9) — 📺 Fireside Chat with Andrew Ng Andrew Ng A fireside chat with Andrew Ng, hosted by Diyi Yang. Professor Ng is the founder of DeepLearning.AI, co-founder of Coursera, founding lead of Google Brain, and an Adjunct Professor of Computer Science at Stanford. Video
- **Slides:** *(None posted — reconstructed in [missing_slides_L14_L16.md](readings/missing_slides_L14_L16.md))*
- **Recording:** https://youtu.be/aDHf1r6ZZRA · **Transcript:** [transcripts/L14.md](transcripts/L14.md)
- **Readings & Additional Readings:**
  - [Andrew Ng](https://www.andrewng.org)

### L15 · Week 8 (Wed Nov 11) — LLM-as-Judge & Evaluation Infrastructure The three grader types, designing judge prompts, known biases, pairwise vs. pointwise evaluation, non-determinism metrics (pass@k vs. pass^k), harness design, and Anthropic's 8-step roadmap. Slides Video
- **Slides:** [lecture15.pdf](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf) (`slides/lecture15.pdf`)
- **Recording:** https://youtu.be/J61-q-mk9y0 · **Transcript:** [transcripts/L15.md](transcripts/L15.md)
- **Readings & Additional Readings:**
  - [Grace et al. "Demystifying Evals for AI Agents." Anthropic (2026).](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
  - [Zheng et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS (2023).](https://arxiv.org/abs/2306.05685)
  - [Ryan et al. "AutoMetrics: Approximate Human Judgements with Automatically Generated Evaluators." ICLR (2026).](https://arxiv.org/abs/2512.17267)
  - [Zhu et al. "AutoLibra: Agent Metric Induction from Open-Ended Human Feedback." ICLR (2026).](https://openreview.net/forum?id=4BjGVZ7Bxn)

### L16 · Week 9 (Mon Nov 16) — 📺 Guest Lecture: SWE-bench Carlos Jimenez , Alexander Wettig Carlos Jimenez and Alexander Wettig (Anthropic), creators of SWE-bench, on the evolution and future of evaluations for coding capabilities and beyond. Video
- **Slides:** *(None posted — reconstructed in [missing_slides_L14_L16.md](readings/missing_slides_L14_L16.md))*
- **Recording:** https://youtu.be/heiGKFgvJvk · **Transcript:** [transcripts/L16.md](transcripts/L16.md)
- **Readings & Additional Readings:**
  - [Carlos Jimenez](https://www.carlosejimenez.com)
  - [Alexander Wettig](https://codecreator.github.io)
  - [Jimenez et al. "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" ICLR (2024).](https://arxiv.org/abs/2310.06770)

### L17 · Week 9 (Wed Nov 18) — Safety Agent Safety & Guardrails Privacy risks of tool access, prompt injection (including indirect injection), red-teaming, sandboxing and permission models, output guardrails, liability considerations, responsible deployment, and human-in-the-loop patterns. Slides Video
- **Slides:** [lecture17.pdf](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf) (`slides/lecture17.pdf`)
- **Recording:** https://youtu.be/svGRZtwuUs4 · **Transcript:** [transcripts/L17.md](transcripts/L17.md)
- **Readings & Additional Readings:**
  - [Shao et al. "PrivacyLens: Evaluating Privacy Norm Awareness of LMs in Action." NeurIPS D&B (2024).](https://arxiv.org/abs/2409.00138)
  - [Zhang & Yang. "Searching for Privacy Risks in LLM Agents via Simulation." arXiv (2025).](https://arxiv.org/abs/2508.10880)
  - [Li. "Agentic LLMs as Powerful Deanonymizers." arXiv (2026).](https://arxiv.org/abs/2601.05918)
  - [Wen et al. "Contextualized Privacy Defense for LLM Agents." arXiv (2026).](https://arxiv.org/abs/2603.02983)
  - [OpenAI. "Understanding Prompt Injections: A Frontier Security Challenge." (2025).](https://openai.com/index/prompt-injections/)
  - [Anthropic. "Anthropic's Responsible Scaling Policy." (2023).](https://www.anthropic.com/news/anthropics-responsible-scaling-policy)

### L18 · Week 11 (Mon Nov 30) — Coding Agents & Proactive Agents Coding & Software Agents How coding agents work end to end: the SWE-agent, Claude Code, and OpenHands architectures, scaffolds as design decisions, SWE-bench and the 4-tuple framework in practice, and the future of software development with agents. Slides Video
- **Slides:** [lecture18.pdf](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf) (`slides/lecture18.pdf`)
- **Recording:** https://youtu.be/kx6314HoVPI · **Transcript:** [transcripts/L18.md](transcripts/L18.md)
- **Readings & Additional Readings:**
  - [Yang et al. "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering." NeurIPS (2024).](https://arxiv.org/abs/2405.15793)
  - [Wang et al. "OpenHands: An Open Platform for AI Software Developers." ICLR (2025).](https://arxiv.org/abs/2407.16741)
  - [Anthropic. "Claude Code: Best Practices for Agentic Coding." (2025).](https://www.anthropic.com/engineering/claude-code-best-practices)
  - [Young. "Effective Harnesses for Long-Running Agents." Anthropic (2025).](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### L19 · Week 11 (Wed Dec 2) — Proactive Agents From reactive to proactive, personal agents: General User Models (GUM), Next Action Prediction, open-source proactive personal agents, privacy and trust implications, and when agents should initiate vs. wait (mixed initiative). Slides Video
- **Slides:** [lecture19.pdf](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf) (`slides/lecture19.pdf`)
- **Recording:** https://youtu.be/qGPH0rxoBwE · **Transcript:** [transcripts/L19.md](transcripts/L19.md)
- **Readings & Additional Readings:**
  - [Shaikh et al. "Creating General User Models from Computer Use." UIST (2025).](https://arxiv.org/abs/2505.10831)
  - [Shaikh et al. "Learning Next Action Predictors from Human-Computer Interaction." arXiv (2026).](https://arxiv.org/abs/2603.05923)
  - [Steinberger. "OpenClaw: Open-source proactive AI agent." (2025).](https://github.com/openclaw/openclaw)

---

## Coursework, Homework Repositories & Project Specs

- **Lecture 5 Starter Code:** [cs329z/lecture5-frameworks](https://github.com/cs329z/lecture5-frameworks) (`assignments/lecture5-frameworks/`)
- **HW1 — Build an Agentic Harness (Weeks 3–6):** [cs329z/assignment1-harness](https://github.com/cs329z/assignment1-harness) (`assignments/assignment1-harness/`)
- **HW2 — Evaluate an Agent (Weeks 6–9):** [cs329z/assignment2-evals](https://github.com/cs329z/assignment2-evals) (`assignments/assignment2-evals/`)
- **HW2 Peer Submissions (104 Tasks Indexed):** [cs329z/hw2-submissions](https://github.com/cs329z/hw2-submissions) ([hw2_submissions_index.md](assignments/hw2_submissions_index.md))
- **Paper Video Handout (Week 8):** [paper_video.pdf](https://web.stanford.edu/class/cs329z/assignments/paper_video.pdf) (`assignments/paper_video.pdf`)
- **Course Project Milestones & Format (`project.html`):** [https://cs329z.stanford.edu/project.html](https://cs329z.stanford.edu/project.html) (summarized in [assignments_summary.md](assignments/assignments_summary.md))