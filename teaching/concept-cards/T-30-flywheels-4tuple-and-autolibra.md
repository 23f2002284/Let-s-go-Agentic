# Concept Card `T-30`: Data Flywheels, `4-Tuple` Benchmarks, Criteria Drift & `AutoLibra`

**Source Alignment:** Stanford CS329Z Lectures 11–13, 15 & HW2 (`Shankar Data Flywheels`, *Who Validates the Validators?*, `tinyBenchmarks`, `AutoLibra`, `AutoMetrics`)  
**Builds On:** [T-12: Evaluation](./T-12-evaluation.md) · [T-24: Reliability & Forensics](./T-24-reliability-and-forensics.md)  
**Companion Module:** [24-04 (Data Flywheels, 4-Tuple Benchmarks & AutoLibra)](../../24-cs329z-additions/04-data-flywheels-validators-and-autolibra/README.md)

---

## 🧠 The One-Line Idea
Rigorous agent evaluation isn't a one-time fixed rubric: lock every benchmark task down with the **`4-Tuple`** (`Request`, isolated `Environment`, bounded `Stopping Criteria`, anti-gaming `Verifier`), audit **Criteria Drift** whenever humans inspect real agent outputs, and induce new judge metrics directly from critiques (`AutoLibra`).

---

## 🌍 Real-World Analogy
Imagine a **Driving Test DMV + Dashcam Review Board**:
- **`4-Tuple` Task Spec:** The route (`Request`), a closed test track with zero GPS cheats (`Environment`), a 20-minute timer (`Stopping Criteria`), and checking safe parking without forcing one exact steering-wheel angle (`Verifier`).
- **Criteria Drift (*"Who Validates the Validators?"*):** Your checklist checked *"stayed in lane"* (`pass`), until reviewing dashcams showed drivers stopping on train tracks! Inspecting real failures updates the rubric (your **Data Flywheel**).
- **`AutoLibra` & `tinyBenchmarks`:** Automatically turn instructors' messy handwritten margin notes into binary pass/fail rules (`AutoLibra`), and test candidates on 15 calibrated obstacle maneuvers instead of 1,000 redundant turns (`tinyBenchmarks`).

---

## 🤔 Why Does This Matter?
1. **Prevent Benchmark Rot & Cheating:** Unpinned packages, leftover `.git` commits, and live internet access invalidate evaluations cleanly caught by `4-Tuple` audits.
2. **Stop Rubber-Stamp Judges:** Pre-written rubrics suffer false passes (`FALSE_PASS`) when models discover loopholes humans hadn't anticipated until seeing real traces.
3. **Human-Calibrated Automation:** Inducing metrics from real human critiques gives automated evaluators high correlation with far fewer labels.

---

## 👀 What It Looks Like in Code
```python
align = measure_validator_alignment(records)  # track FALSE_PASS vs human labels
flywheel_cases = promote_to_flywheel_dataset(records)
new_metrics = induce_autolibra_metrics(
    [r.human_critique for r in records if not r.human_pass],
    llm_proposer=gemini_autolibra_proposer,
)
```

---

## ❓ Self-Check Question
*What is "Criteria Drift" in LLM-as-a-Judge engineering, and why does writing your rubric *before* reading real agent traces guarantee misses?*
