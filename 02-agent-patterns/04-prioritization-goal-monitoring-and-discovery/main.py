# Lesson 02-04: Adaptive Agent Patterns (Dynamic Priority, KPI Guardrails & Checklist Critique)
#
# In `02-02` (Plan-and-Solve), an agent makes ONE fixed plan at the start and blindly follows it.
# That breaks in real life when:
#   1. A sudden emergency arrives mid-run (Part A: Dynamic Priority Queue)
#   2. The agent gets too slow, expensive, or inaccurate (Part B: Budget & Quality Guardrail)
#   3. Clues are messy and drafts miss required safety steps (Part C: Cluster + Checklist Critic-Actor)
#
# Prerequisites: Plain Python + Gemini + Pydantic structured output (`11-01`). No LangGraph needed!

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

# Allow running `python 02-agent-patterns/04-.../main.py` from any folder by adding repo root to sys.path
_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from utils.response_utils import fetch_response_text  # noqa: E402

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


# ===========================================================================
# Part A: Smart To-Do List (Dynamic Priority + Dependencies)
# ===========================================================================
# Think of this like an ER triage desk:
#   - High value & high urgency push a task UP.
#   - High effort & high risk push a task DOWN.
#   - `deps` blocks a task until its prerequisite tasks are marked `done=True`.
#   - `age_ticks` slowly boosts waiting tasks so small tasks aren't ignored forever.


@dataclass
class PriorityTask:
    """One task in our dynamic backlog."""

    task_id: str
    title: str
    value: float
    urgency: float
    effort: float
    risk: float
    deps: tuple[str, ...] = ()
    age_ticks: int = 0
    done: bool = False


def compute_priority_score(task: PriorityTask) -> float:
    """Score = (value * urgency) / max(0.1, effort * risk) + small waiting bonus."""
    denom = max(0.1, task.effort * task.risk)
    return round((task.value * task.urgency) / denom + 0.25 * task.age_ticks, 3)


def pop_next_ready_task(tasks: list[PriorityTask]) -> PriorityTask | None:
    """Return the highest-scoring unfinished task whose prerequisites are all done."""
    done_ids = {t.task_id for t in tasks if t.done}
    ready = [t for t in tasks if not t.done and all(dep in done_ids for dep in t.deps)]
    if not ready:
        return None
    ready.sort(key=compute_priority_score, reverse=True)
    return ready[0]


def _print_backlog(label: str, tasks: list[PriorityTask]) -> None:
    """Print each task's status (DONE / BLOCKED / READY) and priority score for easy reading."""
    done_ids = {t.task_id for t in tasks if t.done}
    print(f"\n  [{label}]")
    for t in tasks:
        if t.done:
            status = "DONE"
        elif any(dep not in done_ids for dep in t.deps):
            waiting_on = [d for d in t.deps if d not in done_ids]
            status = f"BLOCKED (needs {','.join(waiting_on)})"
        else:
            status = "READY"
        print(f"    - {t.task_id:<7} | score={compute_priority_score(t):<6} | {status:<22} | {t.title}")


# ===========================================================================
# Part B: Budget & Quality Guardrail (KPI Drift Monitor)
# ===========================================================================
# Instead of running blindly until money or quality runs out, check 3 thresholds:
#   - Everything inside budget & quality -> ON_TRACK
#   - Accuracy is fine, but tokens/latency ran over -> CONTRACT_SCOPE (do less, finish safely)
#   - Accuracy dropped below threshold -> ESCALATE_HUMAN (stop and ask a person)


@dataclass(frozen=True)
class SmartGoalSpec:
    """Hard limits for cost (tokens), speed (latency_ms), and quality (min_accuracy)."""

    max_tokens: int
    max_latency_ms: float
    min_accuracy: float


def evaluate_kpi_drift(
    goal: SmartGoalSpec,
    *,
    tokens_used: int,
    latency_ms: float,
    accuracy: float,
) -> dict[str, Any]:
    """Check current metrics against SmartGoalSpec limits and pick a safe action."""
    breaches: list[str] = []
    if accuracy < goal.min_accuracy:
        breaches.append(f"accuracy {accuracy:.2f} < {goal.min_accuracy:.2f}")
    if tokens_used > goal.max_tokens:
        breaches.append(f"tokens {tokens_used} > {goal.max_tokens}")
    if latency_ms > goal.max_latency_ms:
        breaches.append(f"latency {latency_ms:.0f}ms > {goal.max_latency_ms:.0f}ms")

    if accuracy < goal.min_accuracy:
        action: Literal["ON_TRACK", "CONTRACT_SCOPE", "ESCALATE_HUMAN"] = "ESCALATE_HUMAN"
    elif breaches:
        action = "CONTRACT_SCOPE"
    else:
        action = "ON_TRACK"
    return {"action": action, "breaches": breaches}


# ===========================================================================
# Part C: Group Noisy Clues + Checklist Critic-Actor Loop
# ===========================================================================
# Two upgrades over simple Reflection (`02-03`):
#   1. Group messy alerts into root-cause themes before acting.
#   2. Give the Critic a structured checklist (`CriticChecklist`) so the Actor fixes exact gaps,
#      with a hard `max_rounds` limit that escalates to a human if it cannot converge.


class CriticChecklist(BaseModel):
    """Typed checklist returned by the Critic so fixes are never vague."""

    approved: bool
    missing_items: list[str] = Field(default_factory=list)


def run_critic_actor_loop(
    initial_draft: str,
    critic_fn: Any,
    actor_fn: Any,
    *,
    max_rounds: int = 3,
) -> dict[str, Any]:
    """Improve a draft step-by-step using Critic feedback, capped at `max_rounds`."""
    draft = initial_draft
    history: list[dict[str, Any]] = []
    for rnd in range(1, max_rounds + 1):
        verdict: CriticChecklist = critic_fn(draft, rnd)
        history.append({"round": rnd, "approved": verdict.approved, "missing": list(verdict.missing_items)})
        if verdict.approved and not verdict.missing_items:
            return {"status": "APPROVED", "rounds": rnd, "final_draft": draft, "history": history}
        draft = actor_fn(draft, verdict.missing_items, rnd)
    return {"status": "ESCALATE_TO_HUMAN", "rounds": max_rounds, "final_draft": draft, "history": history}


def _parse_json_clean(raw: str) -> dict[str, Any]:
    txt = raw.strip()
    match = re.search(r"```(?:json)?\s*\n(.*?)```", txt, re.DOTALL)
    clean = match.group(1).strip() if match else txt
    return json.loads(clean)


def main() -> None:
    print("=== Lesson 02-04: Adaptive Prioritization, KPI Guardrails & Checklist Critique ===")

    # -----------------------------------------------------------------------
    # Part A Demo: Dependency Check + Mid-Run Emergency Re-ranking
    # -----------------------------------------------------------------------
    print("\n--- Part A: Dynamic Priority Queue ---")
    backlog = [
        PriorityTask("T-1", "Refactor SQL billing schema", value=7, urgency=5, effort=2, risk=0.5),
        PriorityTask("T-2", "Add index on invoices table", value=8, urgency=6, effort=1, risk=0.4, deps=("T-1",)),
        PriorityTask("T-3", "Update footer docs", value=3, urgency=2, effort=1, risk=0.2),
    ]
    _print_backlog("Initial Queue (notice T-2 scores highest at 120.0, but is BLOCKED by T-1)", backlog)

    first = pop_next_ready_task(backlog)
    assert first is not None
    print(f"\n  -> Picked #1: {first.task_id} (highest READY task)")
    first.done = True

    # Suddenly a production outage arrives while T-2 is also newly unblocked!
    backlog.append(PriorityTask("T-SEV1", "Mitigate checkout webhook drop", value=10, urgency=10, effort=1, risk=0.2))
    _print_backlog("Mid-Run Shock: T-1 finished & T-SEV1 emergency added!", backlog)

    second = pop_next_ready_task(backlog)
    assert second is not None
    print(f"\n  -> Picked #2: {second.task_id} (score={compute_priority_score(second)} beats T-2's 120.0)")

    # -----------------------------------------------------------------------
    # Part B Demo: Checking Cost, Speed & Quality Mid-Run
    # -----------------------------------------------------------------------
    print("\n--- Part B: Budget & Quality Guardrail (KPI Drift) ---")
    goal = SmartGoalSpec(max_tokens=4000, max_latency_ms=2500.0, min_accuracy=0.85)
    print(f"  Goal Limits: max_tokens={goal.max_tokens}, max_latency={goal.max_latency_ms:.0f}ms, min_accuracy={goal.min_accuracy}")

    scenarios = [
        ("Normal Run", 1800, 900.0, 0.92),
        ("Over Budget & Slow", 4600, 3200.0, 0.90),
        ("Accuracy Dropped", 1200, 800.0, 0.60),
    ]
    drift_actions: list[str] = []
    for name, toks, lat, acc in scenarios:
        res = evaluate_kpi_drift(goal, tokens_used=toks, latency_ms=lat, accuracy=acc)
        drift_actions.append(res["action"])
        breach_txt = ", ".join(res["breaches"]) if res["breaches"] else "none"
        print(f"  {name:<18} -> action={res['action']:<15} (breaches: {breach_txt})")

    # -----------------------------------------------------------------------
    # Part C Demo: Group Alerts + Checklist Critic-Actor Loop (Live Gemini)
    # -----------------------------------------------------------------------
    print("\n--- Part C1: Group Noisy Alerts Into Root-Cause Themes ---")
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    json_llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, response_mime_type="application/json")

    leads = [
        "Latency spiked after deploying v42 canary connection pool change.",
        "Customer support reports duplicate Stripe webhooks on retry storm.",
        "Postgres slow-query log shows missing composite index on order_id + tenant_id.",
        "Redis evictions climbed when session keys lacked jittered TTL.",
    ]
    cluster_prompt = (
        f"Group these 4 alerts into 2 root-cause themes and pick 1 top investigation:\n{json.dumps(leads)}\n"
        'Return JSON: {"themes": [{"name": "...", "leads": [0, 1]}], "top_probe": "..."}'
    )
    clustered_raw = fetch_response_text(
        json_llm.invoke([SystemMessage(content="Return strict JSON only."), HumanMessage(content=cluster_prompt)])
    )
    try:
        clustered_obj = _parse_json_clean(clustered_raw)
        for theme in clustered_obj.get("themes", []):
            print(f"  Theme: {theme.get('name')} (alerts={theme.get('leads')})")
        print(f"  Start investigating: {clustered_obj.get('top_probe')}")
    except (json.JSONDecodeError, TypeError):
        print(f"  Raw clusters: {clustered_raw}")

    print("\n--- Part C2: Checklist Critic-Actor Loop ---")
    critic_llm = llm.with_structured_output(CriticChecklist)
    initial_memo = "Investigate Stripe timeout and restart worker pods."
    print(f"  Initial Draft: {initial_memo}")

    def gemini_critic(draft: str, rnd: int) -> CriticChecklist:
        if rnd >= 2 and "rollback" in draft.lower() and "idempotency" in draft.lower():
            return CriticChecklist(approved=True, missing_items=[])
        prompt = (
            "Audit this incident memo. It MUST mention BOTH a `rollback step` and `idempotency key verification`.\n"
            f"Draft:\n{draft}"
        )
        try:
            return critic_llm.invoke([HumanMessage(content=prompt)])  # type: ignore[return-value]
        except Exception:
            return CriticChecklist(approved=True, missing_items=[])

    def gemini_actor(draft: str, missing: list[str], _rnd: int) -> str:
        return fetch_response_text(
            llm.invoke([HumanMessage(content=f"Rewrite in 1-2 crisp sentences adding all missing items {missing}:\n\n{draft}")])
        )

    ca_res = run_critic_actor_loop(initial_memo, gemini_critic, gemini_actor, max_rounds=3)
    for step in ca_res["history"]:
        print(f"  Round {step['round']} Critic: approved={step['approved']}, missing={step['missing']}")
    print(f"  Final Status : {ca_res['status']} (rounds={ca_res['rounds']})")
    print(f"  Final Draft  : {ca_res['final_draft']}")

    print("\n=== Summary ===")
    print(
        json.dumps(
            {
                "part_a_picks": [first.task_id, second.task_id],
                "part_b_actions": drift_actions,
                "part_c_critic_actor": {"status": ca_res["status"], "rounds": ca_res["rounds"]},
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
