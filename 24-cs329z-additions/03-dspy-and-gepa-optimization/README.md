# Module 24-03: Declarative Prompt Optimization with Live `dspy` (`BootstrapFewShot`, `MIPROv2` & `GEPA`)

**Stanford CS329Z Alignment:** Lectures 05 (*Frameworks — DSPy*) & 09 (*Optimization — MIPROv2 & GEPA*), plus [cs329z/lecture5-frameworks](../../resources/stanford-cs329z/assignments/lecture5-frameworks/README.md)  
**Concept Card:** [T-29 — Declarative DSPy & GEPA Reflective Optimization](../../teaching/concept-cards/T-29-dspy-and-gepa-optimization.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

Manually rewriting prompts (`"be more careful about X"`) mixes **what** task you want solved with **how** you coax a particular model version to solve it.  
**`DSPy`** splits those cleanly—like PyTorch separating layers from an optimizer:
1. **`dspy.Signature`:** Declares strict input/output fields (*what*).
2. **`dspy.Module` (`ChainOfThought` / `ReAct`):** Wires inference steps (*how*).
3. **Optimizers:**
   - **`BootstrapFewShot`:** Runs your module on training inputs, keeps only metric-verified traces, and attaches them as few-shot demos.
   - **`MIPROv2`:** Generates program-aware instructions + searches over `(instruction × demo set)` combinations.
   - **`GEPA` (*Reflective Prompt Evolution*):** Captures failing traces + textual diagnostics (`GEPAFeedbackMetric`), asks a reflection LM *why* a step failed, mutates instructions directly from text traces, and maintains a **Pareto frontier** balancing score and cost—frequently beating `GRPO` RL with far fewer rollouts!

---

## How to Run & Verify

```powershell
# Run live DSPy BootstrapFewShot + live dspy.GEPA optimization against Gemini 2.5 Flash
python "24-cs329z-additions/03-dspy-and-gepa-optimization/main.py"

# Run offline deterministic unit tests using DSPy DummyLM
pytest "24-cs329z-additions/03-dspy-and-gepa-optimization/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Khattab et al. (2024), *DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines* (`arXiv:2310.03714`)
- Opsahl-Ong et al. (2024), *Optimizing Instructions and Demonstrations (`MIPROv2`)* (`arXiv:2406.11695`)
- Agrawal et al. (ICLR 2026), *GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning* (`arXiv:2507.19457`)
