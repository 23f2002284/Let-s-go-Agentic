# Lesson 02-04: Adaptive Prioritization, KPI Guardrails & Checklist Critique

> **Prerequisites:** Pure Python + Gemini + Pydantic structured output ([11-01](../../11-prompting/01-structured-outputs/README.md)). **No LangGraph or MCP required.**  
> **Concept Note:** If reading [T-28](../../teaching/concept-cards/T-28-langgraph-internals-mcp-and-priority.md), read **only the Dynamic Prioritization & KPI Monitoring section** (skip the LangGraph and `FastMCP` parts until Steps 15 and 43).  
> **Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## 🧠 Why This Lesson Exists (Simple Intuition)

In **Plan-and-Solve (`02-02`)**, an agent writes one fixed to-do list at the start and follows it blindly. Real-world agents need three safety and adaptability upgrades (think of an **ER triage nurse**):

1. **Part A — Smart To-Do List (`PriorityTask` + `pop_next_ready_task`):**
   - Scores tasks by `(value * urgency) / max(0.1, effort * risk) + 0.25 * age_ticks`.
   - Respects dependencies (`deps`) so blocked tasks wait until prerequisites are done, and immediately re-ranks if a surprise emergency (`T-SEV1`) arrives mid-run.
2. **Part B — Budget & Quality Guardrail (`SmartGoalSpec` + `evaluate_kpi_drift`):**
   - Watches `tokens_used`, `latency_ms`, and `accuracy` against limits:
     - `ON_TRACK`: inside limits → keep going.
     - `CONTRACT_SCOPE`: accuracy is fine, *but* cost/speed went over → shrink extra work and finish safely.
     - `ESCALATE_HUMAN`: accuracy dropped below minimum → stop and ask a human.
3. **Part C — Group Noisy Alerts & Checklist Critic-Actor (`CriticChecklist` + `run_critic_actor_loop`):**
   - Clusters messy alerts into clean root-cause themes first instead of chasing symptoms one by one.
   - Upgrades plain-text `Reflection` (`02-03`) so the Critic returns a **typed checklist** (`approved: bool`, `missing_items: list[str]`), fixing exact gaps up to `max_rounds=3` before escalating.

---

## ▶ How to Run

```powershell
# 1. Run the live Gemini walkthrough
python "02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/main.py"

# 2. Run the 3 offline deterministic unit tests
pytest "02-agent-patterns/04-prioritization-goal-monitoring-and-discovery/test_lesson.py" -v
```

---

## ✅ What We Observed From Running This

- **Unit tests (`test_lesson.py`):** **`3 passed in 1.40s`**.
- **Live run (`main.py`, exit code `0`):**
  - **Part A:** `T-2` (`score=120.0`) waited cleanly because it was `BLOCKED (needs T-1)`, so **`T-1`** ran first (`score=35.0`). After injecting `T-SEV1` (`score=500.0`), the queue preempted newly ready `T-2` (`120.0`) and picked **`T-SEV1`** next.
  - **Part B:** Routed **`Normal Run -> ON_TRACK`**, **`Over Budget & Slow -> CONTRACT_SCOPE`** (`tokens 4600 > 4000, latency 3200ms > 2500ms`), and **`Accuracy Dropped -> ESCALATE_HUMAN`** (`accuracy 0.60 < 0.85`).
  - **Part C:** Parsed `4` noisy alerts cleanly into `2` themes (`[0, 2, 3]` Database/Cache vs `[1]` Webhooks); **`Critic-Actor`** caught `['rollback step', 'idempotency key verification']` in Round 1 and converged to **`APPROVED` in Round 2**.
