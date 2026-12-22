"""
Module 24-02 (Stanford CS329Z Lectures 06 & 08):
ReWOO Decoupled Tool Planning, MAST Multi-Agent Failure Taxonomy & Scaling Laws.

Demonstrates three production architectural insights:
  Part A: ReWOO (Reasoning WithOut Observation) — emits a #E1/#E2 placeholder DAG in
          1 planner call, executes independent steps + substitutes outputs in Python, then
          runs 1 solver call (2 LLM calls total vs N+1 sequential ReAct calls).
  Part B: MAST Failure Taxonomy ("Why Do Multi-Agent LLM Systems Fail?") — classifies real
          multi-agent trace logs into FM-1 (Spec/Design), FM-2 (Inter-Agent Misalignment),
          and FM-3 (Verification/Termination) defects.
  Part C: Science of Scaling Agent Systems — compares single-agent vs multi-agent latency,
          token cost, and coordination error amplification under sequential vs parallel coupling.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from utils.response_utils import fetch_response_text  # noqa: E402

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


# ---------------------------------------------------------------------------
# Part A: ReWOO Decoupled Planner & Placeholder DAG Executor
# ---------------------------------------------------------------------------


class ReWOOStep(BaseModel):
    plan_thought: str
    var: str = Field(description="Placeholder symbol such as '#E1', '#E2'.")
    tool_name: str
    tool_arg: str = Field(description="Argument string; may reference prior '#E1', '#E2' variables.")


class ReWOOPlan(BaseModel):
    steps: list[ReWOOStep]


def _substitute_vars(text: str, env: dict[str, str]) -> str:
    """Replace #E1, #E2, ... placeholders in longest-name-first order."""
    out = text
    for key in sorted(env.keys(), key=len, reverse=True):
        out = out.replace(key, env[key])
    return out


def execute_rewoo_plan(
    plan: ReWOOPlan,
    tool_registry: dict[str, Callable[[str], str]],
    solver_fn: Callable[[str, dict[str, str]], str],
    question: str,
) -> dict[str, Any]:
    """
    Execute a ReWOO placeholder plan deterministically without re-entering the LLM
    between tool calls, then invoke `solver_fn` exactly once with all #E* evidence.
    """
    env: dict[str, str] = {}
    trace: list[dict[str, str]] = []

    for step in plan.steps:
        if step.tool_name not in tool_registry:
            raise KeyError(f"Unknown tool '{step.tool_name}' referenced in ReWOO step {step.var}")
        resolved_arg = _substitute_vars(step.tool_arg, env)
        obs = str(tool_registry[step.tool_name](resolved_arg))
        env[step.var] = obs
        trace.append(
            {
                "var": step.var,
                "tool": step.tool_name,
                "raw_arg": step.tool_arg,
                "resolved_arg": resolved_arg,
                "observation": obs,
            }
        )

    final_answer = solver_fn(question, env)
    # Planner (1 LLM call) + Solver (1 LLM call) = 2 LLM calls regardless of tool count.
    return {
        "final_answer": final_answer,
        "evidence": env,
        "trace": trace,
        "rewoo_llm_calls": 2,
        "equivalent_react_llm_calls": len(plan.steps) + 1,
    }


# ---------------------------------------------------------------------------
# Part B: MAST Failure Taxonomy Diagnostics (Cemri et al. 2025)
# ---------------------------------------------------------------------------

MAST_CATEGORIES = {
    "FM-1": "System Design & Specification Failure (role drift, redundant work, unclear stop rule)",
    "FM-2": "Inter-Agent Misalignment (ignored peer output, goal conflict, context drop)",
    "FM-3": "Verification & Termination Failure (unverified claim accepted, missing final check, premature exit)",
}


@dataclass
class AgentTurn:
    turn: int
    agent: str
    role: str
    action: str
    content: str
    referenced_peers: list[str] = field(default_factory=list)
    verified: bool = True


@dataclass
class MASTFailure:
    code: str
    category: str
    turn: int
    agent: str
    evidence: str


def diagnose_mast_failures(turns: list[AgentTurn]) -> list[MASTFailure]:
    """
    Audit a multi-agent conversation log for canonical MAST failure modes:
      - FM-1.2: Duplicate/redundant work already completed by an earlier turn
      - FM-1.3: Role violation (e.g., Reviewer writing deployment mutating commands)
      - FM-2.1: Inter-agent derailment / ignoring an explicit peer blocker
      - FM-3.1: Accepting an unverified claim or declaring completion on failing tests
    """
    findings: list[MASTFailure] = []
    completed_actions: set[str] = set()
    active_blockers: list[tuple[int, str, str]] = []

    for t in turns:
        action_key = t.action.strip().lower()
        lower = t.content.lower()

        if action_key and action_key != "chat" and action_key in completed_actions:
            findings.append(
                MASTFailure(
                    code="FM-1.2",
                    category=MAST_CATEGORIES["FM-1"],
                    turn=t.turn,
                    agent=t.agent,
                    evidence=f"Redundant execution of '{t.action}' already finished earlier.",
                )
            )
        if action_key and action_key != "chat":
            completed_actions.add(action_key)

        if t.role.lower() == "critic" and ("deploy" in action_key or "mutate" in action_key):
            findings.append(
                MASTFailure(
                    code="FM-1.3",
                    category=MAST_CATEGORIES["FM-1"],
                    turn=t.turn,
                    agent=t.agent,
                    evidence=f"Role boundary drift: Critic agent invoked '{t.action}'.",
                )
            )

        if "blocker:" in lower or "reject:" in lower:
            active_blockers.append((t.turn, t.agent, t.content))

        if active_blockers and ("approved" in lower or "shipped" in lower) and not t.referenced_peers:
            blk_turn, blk_agent, _ = active_blockers[-1]
            findings.append(
                MASTFailure(
                    code="FM-2.1",
                    category=MAST_CATEGORIES["FM-2"],
                    turn=t.turn,
                    agent=t.agent,
                    evidence=f"{t.agent} ignored active blocker raised by {blk_agent} at turn {blk_turn}.",
                )
            )

        if not t.verified and ("done" in lower or "all tests pass" in lower or "approved" in lower):
            findings.append(
                MASTFailure(
                    code="FM-3.1",
                    category=MAST_CATEGORIES["FM-3"],
                    turn=t.turn,
                    agent=t.agent,
                    evidence="Declared success or approval without verification proof.",
                )
            )

    return findings


# ---------------------------------------------------------------------------
# Part C: Science of Scaling Agent Systems (Coordination Cost Tradeoff)
# ---------------------------------------------------------------------------


def recommend_agent_topology(
    subtasks: int,
    coupling_score: float,
    tool_calls_per_subtask: int = 3,
    handoff_overhead_tokens: int = 650,
) -> dict[str, Any]:
    """
    Model coordination tax vs parallel throughput ("Towards a Science of Scaling Agent Systems"):
      - High `coupling_score` (0..1): tasks share mutable sequential state -> single-agent wins
        because MAS duplicates shared context + adds handoff failure compounding.
      - Low `coupling_score` + many separable subtasks: MAS wins in wall-clock latency while
        isolating contexts.
    """
    if not (0.0 <= coupling_score <= 1.0):
        raise ValueError("coupling_score must lie in [0.0, 1.0].")

    base_work_tokens = subtasks * tool_calls_per_subtask * 320
    single_error_prob = 1.0 - (0.97 ** subtasks)
    single_wall_sec = subtasks * 1.4

    mas_handoff_tax = max(0, subtasks - 1) * handoff_overhead_tokens * (1.0 + coupling_score * 1.5)
    mas_tokens = round(base_work_tokens + mas_handoff_tax)
    mas_coord_error = min(0.95, single_error_prob + coupling_score * 0.28 * max(1, subtasks - 1) / subtasks)
    # Tightly coupled tasks serialize despite having multiple agents
    effective_parallelism = 1.0 if coupling_score >= 0.65 else max(1.0, subtasks * (1.0 - coupling_score))
    mas_wall_sec = round((subtasks * 1.4) / effective_parallelism + 0.4 * max(0, subtasks - 1), 2)

    recommended = "single_agent" if (coupling_score >= 0.55 or subtasks <= 1) else "multi_agent"
    return {
        "recommended": recommended,
        "coupling_score": coupling_score,
        "single_agent_tokens": base_work_tokens,
        "multi_agent_tokens": mas_tokens,
        "single_agent_wall_s": round(single_wall_sec, 2),
        "multi_agent_wall_s": mas_wall_sec,
        "single_agent_fail_risk": round(single_error_prob, 3),
        "multi_agent_fail_risk": round(mas_coord_error, 3),
    }


# ---------------------------------------------------------------------------
# Sample Tools, Live Gemini ReWOO Demo & Scaling Printout
# ---------------------------------------------------------------------------

MOCK_TOOLS: dict[str, Callable[[str], str]] = {
    "lookup_owner": lambda svc: {"checkout-api": "Team Payments (Alice)", "auth-edge": "Team Identity (Bob)"}.get(svc.strip(), "Unknown"),
    "lookup_oncall_slack": lambda owner: "#oncall-payments" if "Payments" in owner else "#oncall-core",
    "fetch_error_budget": lambda svc: "14% remaining (SEV-2 burn rate)" if "checkout" in svc else "92% healthy",
}


def run_demo() -> None:
    print("=== Module 24-02: ReWOO Planning, MAST Failures & MAS Scaling ===\n")

    question = "Find the owner of checkout-api, look up their Slack channel, and check checkout-api error budget."
    has_key = bool(os.getenv("GEMINI_API_KEY"))

    if has_key:
        llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, temperature=0.0)
        planner = llm.with_structured_output(ReWOOPlan)
        plan = planner.invoke(
            [
                SystemMessage(
                    content=(
                        "Create a minimal ReWOO placeholder plan using ONLY these tools:\n"
                        "- lookup_owner(service_name) -> returns owner name/team\n"
                        "- lookup_oncall_slack(owner_string) -> returns Slack channel\n"
                        "- fetch_error_budget(service_name) -> returns burn rate\n"
                        "Reference earlier outputs using exact '#E1', '#E2' placeholders."
                    )
                ),
                HumanMessage(content=question),
            ]
        )

        def gemini_solver(q: str, evidence: dict[str, str]) -> str:
            ev_lines = "\n".join(f"{k} = {v}" for k, v in evidence.items())
            resp = llm.invoke(
                [
                    SystemMessage(content="Answer the user concisely using ONLY the supplied #E* evidence."),
                    HumanMessage(content=f"Question: {q}\n\nEvidence:\n{ev_lines}"),
                ]
            )
            return fetch_response_text(resp)
    else:
        plan = ReWOOPlan(
            steps=[
                ReWOOStep(plan_thought="Identify service owner", var="#E1", tool_name="lookup_owner", tool_arg="checkout-api"),
                ReWOOStep(plan_thought="Get error budget", var="#E2", tool_name="fetch_error_budget", tool_arg="checkout-api"),
                ReWOOStep(plan_thought="Resolve owner Slack", var="#E3", tool_name="lookup_oncall_slack", tool_arg="#E1"),
            ]
        )

        def gemini_solver(q: str, evidence: dict[str, str]) -> str:
            return f"Owner={evidence.get('#E1')} | Budget={evidence.get('#E2')} | Slack={evidence.get('#E3')}"

    result = execute_rewoo_plan(plan, MOCK_TOOLS, gemini_solver, question)
    print(f"Part A (ReWOO vs ReAct, {'Live Gemini' if has_key else 'Offline Fallback'}):")
    for item in result["trace"]:
        print(f"  {item['var']}: {item['tool']}({item['raw_arg']} -> {item['resolved_arg']!r}) => {item['observation']}")
    print(f"  Final Answer: {result['final_answer']}")
    print(f"  LLM Calls: ReWOO={result['rewoo_llm_calls']} vs Sequential ReAct={result['equivalent_react_llm_calls']}\n")

    print("Part B (MAST Multi-Agent Failure Diagnosis):")
    buggy_turns = [
        AgentTurn(1, "Alice", "researcher", "scan_logs", "Found DB pool exhaustion on replica-2.", verified=True),
        AgentTurn(2, "Bob", "critic", "deploy_hotfix", "BLOCKER: Missing rollback script; cannot deploy yet.", verified=True),
        AgentTurn(3, "Alice", "researcher", "scan_logs", "Re-ran identical log scan redundantly.", verified=True),
        AgentTurn(4, "Carol", "coordinator", "finalize", "All tests pass and approved for prod!", referenced_peers=[], verified=False),
    ]
    for f in diagnose_mast_failures(buggy_turns):
        print(f"  [{f.code}] Turn {f.turn} ({f.agent}): {f.evidence}")

    print("\nPart C (Science of Scaling Agent Systems — Coupling Regimes):")
    for label, coupling in [("Tightly Coupled Stateful Edit (0.85)", 0.85), ("Decomposable Independent Checks (0.15)", 0.15)]:
        rec = recommend_agent_topology(subtasks=4, coupling_score=coupling)
        print(
            f"  {label}: recommend={rec['recommended']} | "
            f"1-agent({rec['single_agent_tokens']} tok, {rec['single_agent_wall_s']}s, fail={rec['single_agent_fail_risk']}) vs "
            f"MAS({rec['multi_agent_tokens']} tok, {rec['multi_agent_wall_s']}s, fail={rec['multi_agent_fail_risk']})"
        )


if __name__ == "__main__":
    run_demo()
