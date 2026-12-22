# Challenge 24-04 · `EvalGen`-Style Validator Alignment & `HW2` Peer Task Gate

> **Domain:** Agent QA & Evaluation Platform · **Builds on:** [main.py](main.py)

## Why This Matters

In Stanford CS329Z **HW2** (and production AI eval teams), teams review dozens of peer-submitted tasks and LLM-judge pipelines. Without automated `4-Tuple` checks and criteria-drift measurement, leaky `.git` benchmarks and blind judges quietly approve broken agents.

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched) using the helpers in `main.py`:

1. **Build an Automated `HW2` Task Submission Gate:**
   - Parse 5 candidate `FourTupleTask` definitions inspired by [hw2_submissions_index.md](../../resources/stanford-cs329z/assignments/hw2_submissions_index.md), rejecting any task lacking pinned deps, git wipe, or bounded turn/timeout limits.
2. **Run a Criteria-Drift Alignment Loop (`>= 8` Traces):**
   - Score 8 agent traces with an initial heuristic validator, inject post-hoc `human_critique` annotations on failure cases, and compute validator `precision`, `recall`, and `f1` via `measure_validator_alignment(...)`.
   - Call `induce_autolibra_metrics(...)` with Gemini (`gemini-2.5-flash`) to propose new judge dimensions, re-score the same 8 traces, and verify `f1` rises significantly after flywheel updates!
3. **Add `pytest` Assertions:**
   - Verify: (a) leaky tasks fail `audit_four_tuple_task`, (b) re-aligned `AutoLibra` rules eliminate `false_pass_count`, and (c) `tiny_benchmark_estimate` tracks full-set score cleanly.
