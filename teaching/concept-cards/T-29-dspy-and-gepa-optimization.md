# Concept Card `T-29`: Declarative `DSPy`, `MIPROv2` & `GEPA` Reflective Prompt Evolution

**Source Alignment:** Stanford CS329Z Lectures 05 & 09 (`lecture5-frameworks`, Khattab et al. 2024, `MIPROv2`, `GEPA` ICLR 2026)  
**Builds On:** [T-13: Prompt Engineering](./T-13-prompt-engineering.md) · [T-26: Agent SFT & RL](./T-26-agent-sft-rl-and-systems.md)  
**Companion Module:** [24-03 (DSPy & GEPA Optimization)](../../24-cs329z-additions/03-dspy-and-gepa-optimization/README.md)

---

## 🧠 The One-Line Idea
Instead of hand-editing prompt wording for a specific model, declare **what** inputs and outputs you want (`dspy.Signature`), wire **how** modules compose (`dspy.ChainOfThought`), and compile prompts automatically via verified demos (`BootstrapFewShot`), Bayesian search (`MIPROv2`), or **trace-reflective text evolution (`GEPA`)**.

---

## 🌍 Real-World Analogy
Think of **`PyTorch` vs. manual weight tuning**:
- **Manual Prompts:** Editing weights in a spreadsheet by trial and error every time you switch GPUs.
- **`DSPy`:** Separates your forward architecture (`Signature` + `Module`) from the optimizer (`BootstrapFewShot`, `MIPROv2`, `GEPA`).
- **`GEPA` (*Reflective Prompt Evolution*):** Acts like a **film-room coach reading the exact game tape + referee notes** (`GEPAFeedbackMetric`) to rewrite only the play call that fumbled, while keeping a Pareto trophy shelf balancing **win rate vs. token budget**.

---

## 🤔 Why Does This Matter?
1. **Model Portability:** Swapping models (`gemini-2.5-flash` → `gemini-3.1-pro-preview`) simply means recompiling your `dspy` pipeline against the same evaluation metric.
2. **Rich Natural-Language Gradient Without Weight Finetuning:** Scalar RL rewards (`0`/`1`) throw away *why* an agent failed; `GEPA` reads explicit failure feedback and achieves strong gains in a tiny fraction of rollouts.
3. **Pareto Budget Control:** Keeps non-dominated prompt variants instead of blindly lengthening prompts with 20 few-shot examples.

---

## 👀 What It Looks Like in Code
```python
class TriageSig(dspy.Signature):
    ticket: str = dspy.InputField()
    route: str = dspy.OutputField()

compiled = dspy.GEPA(
    metric=feedback_metric,  # returns dspy.Prediction(score=..., feedback="Why it failed...")
    max_metric_calls=16,
    candidate_selection_strategy="pareto",
    reflection_lm=dspy.LM("gemini/gemini-2.5-flash"),
).compile(dspy.ChainOfThought(TriageSig), trainset=train, valset=dev)
```

---

## ❓ Self-Check Question
*Why does `GEPA` often beat brute-force prompt guessing and require far fewer rollouts than RL (`GRPO`) when optimizing an API-hosted LLM?*
