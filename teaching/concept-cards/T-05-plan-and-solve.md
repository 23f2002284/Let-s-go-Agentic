# Concept Card: T-05 · Plan-and-Solve — Why Planning Matters

## 🧠 The One-Line Idea
Instead of improvising step-by-step from scratch, a Plan-and-Solve agent writes an explicit multi-step checklist first, executes each step, and **replans** if an obstacle appears.

## 🌍 Real-World Analogy
A **road-trip navigator** vs. wandering turn-by-turn without a map. You plot the full route before leaving the driveway (Plan), drive each leg (Solve), and only recalculate the route if a highway exit is closed ahead (Replan).

## 🤔 Why Does This Matter in AI Agents?
Pure reactive loops can wander in circles or forget early goals on complex 6-step tasks. Separating **planning** from **execution** makes progress inspectable ("failed at step 3 of 5") and allows cheaper executor calls per step.

## 👀 What It Looks Like in Code (10 lines max)
```python
plan: list[str] = planner_llm.invoke(f"Break goal into steps: {goal}")
results = []
for step in plan:
    out = executor.invoke({"step": step, "prior": results})
    if "BLOCKED" in out:
        plan = planner_llm.invoke(f"Replan after: {out}")
    results.append(out)
```

## ❓ The Question to Ask Yourself After
*Why might "just winging it" without an upfront plan fail on multi-part research tasks — and when is planning overkill?*

## 🔗 Next Concept to Read
`T-06: Reflection — The Agent That Checks Its Own Work` ([T-06-reflection.md](T-06-reflection.md))
