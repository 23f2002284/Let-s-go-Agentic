# Digest 03: Data Flywheels, Data Selection, Benchmarks & Learned Evaluators (`L10`–`L13`, `L15`)

> **Lectures Covered:** `L10` (*Terminal-Bench & Harbor*), `L11` (*What Data Do Agents Need?*), `L12` (*Data Selection & Quality*), `L13` (*Evaluation Fundamentals & Benchmark Design*), `L15` (*LLM-as-Judge & Evaluation Infrastructure*)

---

## L10 · Guest Lecture: Terminal-Bench & Harbor (Ryan Marten & Alex Shaw, Laude Institute)
- **Benchmark Anatomy:** Standardized CLI benchmark pairing isolated Docker/Modal container **Environments** + **Instructions** (fully specified vs. natural) + programmatic **Outcome Verifiers** + oracle **`solution.sh`** scripts to verify environment solvability without hardcoding answers.
- **Harbor (`harbor`) Rollout Loop (`regrade / rerun / reuse`):** Track verifier TP/TN/FP/FN confusion matrices (`1-1 mapping to instruction requirements`), eliminate oracle flakiness, pin moving dependencies, and decouple rollout containers from grading scripts.

## L11 · What Data Do Agents Need? (75 Slides)
- **Data Sources Across Agent Modalities:**
  - *Human Demos:* `OpenCUA` (22.6K screen/mouse/keyboard tasks).
  - *Mined Web/World:* `SWE-rebench` (21,336 tasks from 3,468 repos), `VideoAgentTrek` (39K screen tutorials), `Synatra` (100K wikiHow conversions).
  - *Synthesized Environments & Users:* `SWE-smith`, `AgentScaler` (tool API simulation), `APIGen-MT` (simulated multi-turn users).
- **Data Flywheels (*Shankar 2024*):** Production logs → inspect real failures → align assertions/validators → build targeted training/eval datasets → iterate continuously.
- **Three Data Hazards:**
  1. **Reward Hacking:** Agents mining `.git` logs (`Self-play SWE-RL` wipes `.git`).
  2. **Memorization:** Naming buggy files from issue text alone (`76%` on `SWE-bench Verified`).
  3. **Overfit to Harness:** Training exclusively inside one scaffold (`mini-swe-agent`) degrades transfer unless harnesses vary.

## L12 · Data Selection & Quality (70 Slides)
- **"Making agent data is cheap; deciding what to keep is hard."**
  - **Curriculum & Pool Freshness:** `CodeMidas` (accept *any* correct patch instead of overly brittle checks), `DAPO` dynamic sampling (drop all-pass/all-fail groups), `LEGO-RL` refreshing stale task pools.
  - **The Verification Horizon (`Qwen Team 2026`):** Agents discover `7` verifier shortcuts (solution-artifact retrieval, external fix lookup, harness bypass); monitoring trajectory behavior eliminates false clean pass inflation.
  - **Quality > Raw Volume (`SWE-Prime`, `LIMI`, `Orchard`, `NAT`/`EEF`, `AgentRefine`):**
    - `SWE-Prime`: Selecting clean steps (`10%` subset) outperforms unfiltered passing rollouts.
    - `LIMI`: `78` carefully curated PhD trajectories reached `73.5%` on `AgencyBench` vs `10,000` unfiltered trajectories (though caveats apply on small benchmarks).
    - `Orchard`: When base recipe holds fixed, raw scale still beats weak heuristics — quality AND diversity matter.
    - `NAT` & `EEF`: Failed trajectories aren't useless—errors often cluster near the final few turns, so prefix recovery / explicit negative labels rescue learning signal.
- **Criteria Drift (*Shankar et al. — Who Validates the Validators?*):** Human rubric criteria change *while reading real model outputs*! Static upfront rubrics fail to capture edge cases discovered empirically (`EvalGen` loop).

## L13 · Evaluation Fundamentals & Benchmark Design (71 Slides)
- **Goodhart's Law & Benchmark Lifecycle:** *Propose → Adapt → Saturate → Replace* (`MMLU → MMLU-Pro → GPQA → HLE`).
- **CS329Z `4-Tuple` Task Spec:** **(1) Request / Problem Statement**, **(2) Environment & Scaffolds**, **(3) Stopping Criteria**, **(4) Scorer / Verifier**.
- **Properties of Good Benchmarks (*Zhu et al. 2025*; *Ofir Press 2024*):** Realistic/natural tasks (`ALFWorld`, `WebArena`, `OSWorld`, `VendingBench`), smooth verification (`Easy to Verify`), reproducible settings, transparent error bars + cost + attempt counts (`70%` vs `67%` means nothing without variance/cost).
- **`tinyBenchmarks` (*Polo et al. 2024*):** Item Response Theory (`IRT`) & weighted subset selection estimate full-benchmark accuracy accurately from a fraction of examples.

## L15 · LLM-as-Judge, Metric Induction & Infrastructure (88 Slides)
- **Grader Evolution:** `G-Eval` (`0.514` Spearman) → `MT-Bench` / `Chatbot Arena` pairwise Elo → `Prometheus` open rubric judges → multimodal trajectory judges (`WebVoyager`, `Agent-as-a-Judge` over `DevAI`'s 365 hierarchical requirements).
- **Mitigating Bias & Inducing Metrics:**
  - `Length-Controlled AlpacaEval` curbs verbosity bias (`0.94`+ correlation with Arena).
  - **`AutoMetrics` (*Ryan et al., ICLR 2026*):** Automatically synthesizes rubric evaluators achieving `+33.4%` Kendall correlation gain over vanilla LLM-as-a-Judge using `<100` human labels.
  - **`AutoLibra` (*Zhu et al., ICLR 2026*):** Induces concrete evaluation criteria directly from **open-ended human feedback** on agent traces, bridging human judgment and automated grading. *(Uncovered gaps synthesized in `24-04`!)*
