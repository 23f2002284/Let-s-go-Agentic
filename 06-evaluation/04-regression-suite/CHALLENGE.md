# Challenge 5.7: CI Gate & Automated Regression Blocker

> Saved for later — complete after finishing the core modules!

## Why This Matters

A regression suite only protects production if it can **fail a build** when quality drops below baseline.

## Your Mission

1. Extend `06-evaluation/04-regression-suite/main.py` to compare the latest candidate run against the **last `PASS` baseline** stored in `eval_history.jsonl`.
2. Add a `check_release_gate(baseline, candidate, min_pass_rate=0.9)` function that raises `SystemExit(1)` if:
   - `candidate["pass_rate"] < baseline["pass_rate"]`, OR
   - `candidate["hallucination_count"] > baseline["hallucination_count"]`, OR
   - Any individual Golden Case regressed (`PASS -> FAIL`).
3. Test the gate by creating a deliberately sloppy `v3_broken` prompt and proving the script exits non-zero!
