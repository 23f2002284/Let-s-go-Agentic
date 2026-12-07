# Quest 6 · Reflection & Critique (`03-reflection-and-critique`)

Implements the **Generator ↔ Critic** self-correction loop (`ReflectionAgent`) that iteratively refines generated Python code until the Critic outputs `"APPROVED"` or `max_iterations` is hit.

## Files

- `main.py` — Runs up to 3 iterations of `generate_code()` → `review_code()` on a negative-number / empty-list edge-case task.

## How to Run

```bash
python 02-agent-patterns/03-reflection-and-critique/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Improve output reliability by isolating generation from structured critique inside a bounded loop.
2. **What Can Go Wrong:**
   - An LLM Critic can hallucinate `"APPROVED"` on subtle runtime bugs unless paired with deterministic verification.
   - Without `max_iterations`, Creator and Critic can argue indefinitely.
3. **Success Criteria:**
   - Critic feedback is fed cleanly back into the next generation attempt until approval or iteration cap.
