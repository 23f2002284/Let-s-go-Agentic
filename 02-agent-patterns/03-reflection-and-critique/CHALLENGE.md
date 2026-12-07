# Challenge 02-03 · Real `pytest` Execution Gate for Reflection

> **Domain:** Software Engineering · **Builds on:** [main.py](main.py)

## Why This Matters

In [main.py](main.py), the Critic only *reads* the code visually — real coding agents pair LLM critique with an objective **compiler / unit-test runner**.

## Your Mission

1. Write a deterministic test suite (`test_find_max.py` or inline temp test file) covering empty lists, all-negative lists (`[-10, -3, -50]`), single-element lists, and duplicates.
2. Update `review_code` so it first executes `pytest` in a subprocess on the generated code; if `pytest` fails, feed the **exact assertion traceback** + LLM critique back to `generate_code` (never allow `"APPROVED"` unless `returncode == 0`).
3. Deliberately inject a subtle bug in Iteration 1 (e.g., `max_val = 0`) and prove the `pytest`-gated reflection loop catches and fixes it automatically.
