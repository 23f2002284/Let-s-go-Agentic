# Module 24-04: Data Flywheels, `4-Tuple` Benchmarks, Criteria Drift & `AutoLibra`

**Stanford CS329Z Alignment:** Lectures 11 (*Data Flywheels*), 12 (*Data Selection & Quality*), 13 (*Evaluation Fundamentals*), 15 (*AutoLibra / AutoMetrics*) & [HW2 (`assignment2-evals`)](../../resources/stanford-cs329z/assignments/assignment2-evals/README.md)  
**Concept Card:** [T-30 — Data Flywheels, 4-Tuple Benchmarks & AutoLibra](../../teaching/concept-cards/T-30-flywheels-4tuple-and-autolibra.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

1. **The `4-Tuple` Benchmark Framework:** Every serious eval task needs **(1) Request**, **(2) Reproducible Isolated Environment** (pinned packages, wiped `.git`, blocked external search leakage), **(3) Bounded Stopping Criteria**, and **(4) Outcome Verifier** that validates results without unfairly failing clean alternative patches (`CodeMidas`).
2. **Data Flywheels & Criteria Drift (*"Who Validates the Validators?"*):** Pre-written rubrics almost always go stale once engineers inspect *actual* failing agent traces (`FALSE_PASS` where an agent technically meets the checklist while doing something unacceptable like unindexed `SELECT *`). Auditing validator-vs-human drift feeds real edge cases back into a **golden regression flywheel**.
3. **`AutoLibra` + `tinyBenchmarks`:** Instead of hand-writing judge rubrics blindly, **`AutoLibra`** turns unstructured human trace critiques directly into concrete yes/no evaluator criteria, while **`tinyBenchmarks`** estimates whole-suite performance accurately from a tiny weighted subset of anchors.

---

## How to Run & Verify

```powershell
# Run live demo (uses Gemini 2.5 Flash AutoLibra metric proposer when GEMINI_API_KEY is set)
python "24-cs329z-additions/04-data-flywheels-validators-and-autolibra/main.py"

# Run deterministic unit tests (offline)
pytest "24-cs329z-additions/04-data-flywheels-validators-and-autolibra/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Shankar et al. (2024), *Who Validates the Validators? Aligning LLM-Assisted Evaluation with Human Preferences* (`arXiv:2404.12272`)
- Shankar (2024), *Data Flywheels for LLM Applications*
- Polo et al. (2024), *tinyBenchmarks: Evaluating LLMs with Fewer Examples* (`arXiv:2402.14992`)
- Zhu et al. (ICLR 2026), *AutoLibra: Agent Metric Induction from Open-Ended Human Feedback*
