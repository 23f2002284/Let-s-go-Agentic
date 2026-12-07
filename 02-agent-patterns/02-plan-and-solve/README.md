# Quest 5 · Plan-and-Solve (`02-plan-and-solve`)

Separates **strategic planning** (`gemini-2.5-pro` generating a JSON `steps` list) from **step-by-step execution** (`gemini-2.5-flash` solving each step sequentially with accumulated context).

## Files

- `main.py` — Runs `PlanAndSolveAgent.create_plan()` followed by `execute_plan()`.

## How to Run

```bash
python 02-agent-patterns/02-plan-and-solve/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Decompose a multi-part goal into ordered steps before executing, using a stronger planner model and a cheaper executor model.
2. **What Can Go Wrong:**
   - Static upfront plans break when an earlier step fails or discovers new constraints.
   - Accumulated context grows linearly across many steps.
3. **Success Criteria:**
   - Output cleanly separates the planned steps from per-step execution results.
