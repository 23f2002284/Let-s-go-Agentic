# Concept Card: T-06 · Reflection — The Agent That Checks Its Own Work

## 🧠 The One-Line Idea
Reflection splits generation from evaluation: a Creator produces a draft, a separate Critic (or real unit test!) finds flaws, and the Creator refines until passing or hitting `max_rounds`.

## 🌍 Real-World Analogy
Writing an important email and **sleeping on it until morning** — or handing your draft to a ruthless **copy editor**. "Morning-you" spots awkward phrasing and missing numbers immediately. In agents, the critic runs in milliseconds right inside the loop.

## 🤔 Why Does This Matter in AI Agents?
LLMs rarely nail strict constraints (code correctness, schema compliance, tone, zero hallucinations) on the very first pass. A bounded Generate → Critique → Revise loop reliably boosts quality — especially when the critic uses **objective feedback** like real `pytest` errors!

## 👀 What It Looks Like in Code (10 lines max)
```python
draft = creator.invoke(task)
for _ in range(MAX_ROUNDS):
    critique = critic.invoke(f"Check for bugs/gaps:\n{draft}")
    if critique.approved:
        break
    draft = creator.invoke(f"Fix this critique:\n{critique.notes}\n\n{draft}")
return draft
```

## ❓ The Question to Ask Yourself After
*What stops a reflection loop from running forever — and why is an objective tool check (like running tests) even stronger than an LLM critic alone?*

## 🔗 Next Concept to Read
`T-07: Orchestrator-Worker — The Boss and the Team` ([T-07-orchestrator-worker.md](T-07-orchestrator-worker.md))
