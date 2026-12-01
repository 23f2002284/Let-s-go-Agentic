# Concept Card: T-07 · Orchestrator-Worker — The Boss and the Team

## 🧠 The One-Line Idea
One Orchestrator agent breaks a broad objective into independent subtasks, delegates each to a specialized Worker agent (often in parallel!), and synthesizes their outputs.

## 🌍 Real-World Analogy
A **film director** doesn't hold the boom mic, sew costumes, and compose the score simultaneously. They give clear, self-contained briefs to the Cinematographer, Sound Designer, and Composer — who work concurrently — and then edit the pieces into one cohesive movie.

## 🤔 Why Does This Matter in AI Agents?
Specialization beats giant one-size-fits-all prompts, and parallel workers (`asyncio.gather`) cut end-to-end latency from `sum(worker_times)` down to `max(worker_times)`. Just remember: workers start fresh, so the Orchestrator must hand each one complete context!

## 👀 What It Looks Like in Code (10 lines max)
```python
tasks = planner.invoke(f"Split into 3 specialist tasks: {goal}")
reports = await asyncio.gather(
    *(run_worker(task) for task in tasks),
    return_exceptions=True,
)
return synthesizer.invoke(f"Merge into final brief:\n{reports}")
```

## ❓ The Question to Ask Yourself After
*What exact information must a worker receive from the Orchestrator so it doesn't hallucinate missing context?*

## 🔗 Next Concept to Read
`T-08: Agent Hand-offs — Passing the Baton` ([T-08-agent-handoffs.md](T-08-agent-handoffs.md))
