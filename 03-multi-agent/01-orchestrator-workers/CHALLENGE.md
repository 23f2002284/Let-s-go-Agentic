# Challenge 03-01 · 2-Stage Dependency DAG Orchestrator

> **Domain:** Editorial / Market Research · **Builds on:** [main.py](main.py)

## Why This Matters

In [main.py](main.py), all tasks run sequentially even when two researchers could run in parallel before the writer starts. Real orchestrators model **task dependencies**.

## Your Mission

1. Extend the Orchestrator JSON schema so each task includes `id`, `worker`, `instruction`, and `depends_on: list[str]`.
2. Add a DAG scheduler that executes tasks with satisfied dependencies concurrently (e.g., `Researcher` + `FactChecker` in Wave 1, then `Writer` depending on both in Wave 2, then `Editor` in Wave 3).
3. Detect circular dependencies (`CycleError`) before execution and print total waves + wall-clock time saved vs strictly sequential execution.
