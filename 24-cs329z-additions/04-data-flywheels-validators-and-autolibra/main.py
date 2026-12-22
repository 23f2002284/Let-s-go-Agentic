"""
Module 24-04 (Stanford CS329Z Lectures 11, 12, 13, 15 & HW2):
Data Flywheels, 4-Tuple Benchmarks, Criteria Drift ("Who Validates the Validators?") & AutoLibra.

Demonstrates:
  Part A: Auditing candidate agent evaluation tasks against CS329Z's 4-Tuple Framework
          (Request, Environment, Stopping Criteria, Verifier) + HW2 anti-leak checks.
  Part B: Measuring Criteria Drift between pre-written rubrics and post-hoc human trace
          inspection ("Who Validates the Validators?"), then promoting failures into a Data Flywheel.
  Part C: AutoLibra metric induction from open-ended human critiques + tinyBenchmarks
          weighted anchor subset estimation.
"""

from __future__ import annotations

import json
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
# Part A: CS329Z 4-Tuple Benchmark Task Auditor
# ---------------------------------------------------------------------------


@dataclass
class FourTupleTask:
    task_id: str
    request: str
    pinned_env: bool
    network_isolated: bool
    wiped_git_history: bool
    max_turns: int | None
    timeout_sec: int | None
    verifier_type: str  # "outcome_tests", "llm_rubric", "exact_string_only"
    accepts_alternative_valid_solutions: bool = True


def audit_four_tuple_task(task: FourTupleTask) -> dict[str, Any]:
    """
    Validate a benchmark task against Stanford CS329Z L13 & HW2 standards:
      1. Request must clearly state deliverable without empty/ambiguous filler.
      2. Environment must pin dependencies, isolate network leakage, and wipe git shortcuts.
      3. Stopping criteria must declare bounded max_turns and timeout_sec.
      4. Scorer should check functional outcomes without brittle exact-string-only matching.
    """
    issues: list[str] = []
    if len(task.request.strip()) < 20:
        issues.append("Request is under-specified (< 20 chars).")
    if not task.pinned_env:
        issues.append("Environment does not pin dependencies (score rot hazard).")
    if not task.network_isolated:
        issues.append("Environment permits live external network (leakage/memorization hazard).")
    if not task.wiped_git_history:
        issues.append("Git commit history left intact (agents can mine gold fixes).")
    if not task.max_turns or not task.timeout_sec:
        issues.append("Stopping criteria missing bounded max_turns or timeout_sec.")
    if task.verifier_type == "exact_string_only" or not task.accepts_alternative_valid_solutions:
        issues.append("Brittle verifier rejects valid alternative implementations (CodeMidas hazard).")
    return {"task_id": task.task_id, "passed_audit": len(issues) == 0, "issues": issues}


# ---------------------------------------------------------------------------
# Part B: Criteria Drift ("Who Validates the Validators?") & Data Flywheel
# ---------------------------------------------------------------------------


@dataclass
class TraceReviewRecord:
    trace_id: str
    user_query: str
    agent_output: str
    validator_pass: bool
    human_pass: bool
    human_critique: str = ""


def measure_validator_alignment(records: list[TraceReviewRecord]) -> dict[str, Any]:
    """
    Detect Criteria Drift between an initial automated validator and human trace judgments.
    High `false_pass_rate` signals that real users reject traces the automated judge rubber-stamped.
    """
    if not records:
        raise ValueError("records must not be empty.")
    tp = sum(1 for r in records if r.validator_pass and r.human_pass)
    fp = sum(1 for r in records if r.validator_pass and not r.human_pass)
    fn = sum(1 for r in records if not r.validator_pass and r.human_pass)
    tn = sum(1 for r in records if not r.validator_pass and not r.human_pass)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    agreement = (tp + tn) / len(records)
    return {
        "total": len(records),
        "agreement": round(agreement, 3),
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "false_pass_count": fp,
        "false_fail_count": fn,
        "criteria_drift_detected": fp > 0 or fn > 0,
    }


def promote_to_flywheel_dataset(records: list[TraceReviewRecord]) -> list[dict[str, Any]]:
    """Convert misaligned traces (human_pass != validator_pass) into golden flywheel eval cases."""
    promoted: list[dict[str, Any]] = []
    for r in records:
        if r.validator_pass != r.human_pass:
            promoted.append(
                {
                    "id": r.trace_id,
                    "input": r.user_query,
                    "candidate_output": r.agent_output,
                    "expected_pass": r.human_pass,
                    "validator_error": "FALSE_PASS" if r.validator_pass else "FALSE_FAIL",
                    "root_critique": r.human_critique,
                }
            )
    return promoted


# ---------------------------------------------------------------------------
# Part C: AutoLibra Metric Induction & tinyBenchmarks Anchor Estimation
# ---------------------------------------------------------------------------


class InducedMetric(BaseModel):
    metric_name: str
    definition: str
    check_question: str = Field(description="Binary yes/no check question grounded in human feedback.")


class AutoLibraMetricSet(BaseModel):
    metrics: list[InducedMetric]


def induce_autolibra_metrics(
    critiques: list[str],
    llm_proposer: Callable[[list[str]], list[InducedMetric]] | None = None,
) -> list[InducedMetric]:
    """
    AutoLibra pattern (Zhu et al., ICLR 2026): induce structured binary/rubric metrics
    directly from open-ended human critique notes gathered during trace review.
    """
    if llm_proposer is not None:
        return llm_proposer(critiques)

    # Deterministic keyword clustering fallback when offline or testing
    induced: list[InducedMetric] = []
    joined = " \n ".join(c.lower() for c in critiques)
    if "limit" in joined or "unbounded" in joined or "full table" in joined:
        induced.append(
            InducedMetric(
                metric_name="bounded_query_guard",
                definition="SQL/read queries include explicit row LIMIT or partition bounds.",
                check_question="Does every SELECT query include an explicit LIMIT or bounded date range?",
            )
        )
    if "format" in joined or "csv" in joined or "markdown" in joined:
        induced.append(
            InducedMetric(
                metric_name="requested_output_format",
                definition="Output strictly matches the user-specified format (e.g., CSV vs prose).",
                check_question="Does the response strictly match the requested file/output format?",
            )
        )
    if "cite" in joined or "hallucinat" in joined or "invent" in joined:
        induced.append(
            InducedMetric(
                metric_name="evidence_grounded_claims",
                definition="Every numeric claim maps directly to an observed tool output.",
                check_question="Are all reported numbers explicitly present in tool results?",
            )
        )
    if not induced:
        induced.append(
            InducedMetric(
                metric_name="task_constraint_satisfaction",
                definition="All explicit user constraints are met.",
                check_question="Did the agent satisfy all explicit user constraints without silent omissions?",
            )
        )
    return induced


def tiny_benchmark_estimate(anchor_scores: dict[str, float], anchor_weights: dict[str, float]) -> float:
    """
    tinyBenchmarks principle (Polo et al. 2024): approximate full 1,000-item benchmark accuracy
    via weighted scoring on a small informative subset of IRT anchor examples.
    """
    if not anchor_scores or set(anchor_scores.keys()) != set(anchor_weights.keys()):
        raise ValueError("anchor_scores and anchor_weights must share non-empty identical keys.")
    total_w = sum(anchor_weights.values())
    if total_w <= 0:
        raise ValueError("Sum of anchor_weights must be positive.")
    weighted = sum(anchor_scores[k] * anchor_weights[k] for k in anchor_scores)
    return weighted / total_w


# ---------------------------------------------------------------------------
# Demo Harness (Live Gemini AutoLibra Proposer when API Key Present)
# ---------------------------------------------------------------------------


def _make_gemini_autolibra_proposer() -> Callable[[list[str]], list[InducedMetric]]:
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, temperature=0.0).with_structured_output(AutoLibraMetricSet)

    def propose(critiques: list[str]) -> list[InducedMetric]:
        bullets = "\n".join(f"- {c}" for c in critiques)
        out = llm.invoke(
            [
                SystemMessage(
                    content=(
                        "You are an AutoLibra evaluation engineer. Given open-ended human critique notes "
                        "about real agent failures, induce 3 crisp, non-overlapping yes/no verifier metrics."
                    )
                ),
                HumanMessage(content=f"Human feedback notes:\n{bullets}"),
            ]
        )
        return out.metrics

    return propose


def run_demo() -> None:
    print("=== Module 24-04: Data Flywheels, 4-Tuple Benchmarks & AutoLibra ===\n")

    # Part A: Audit naive vs rigorous HW2 evaluation tasks
    naive_task = FourTupleTask("hw2-naive", "Fix bug", pinned_env=False, network_isolated=False, wiped_git_history=False, max_turns=None, timeout_sec=None, verifier_type="exact_string_only", accepts_alternative_valid_solutions=False)
    solid_task = FourTupleTask("hw2-harbor-solid", "Fix rounding mismatch in billing/tax.py so all unit tests pass.", pinned_env=True, network_isolated=True, wiped_git_history=True, max_turns=25, timeout_sec=180, verifier_type="outcome_tests", accepts_alternative_valid_solutions=True)

    print("Part A (CS329Z 4-Tuple Task Audits):")
    for t in [naive_task, solid_task]:
        res = audit_four_tuple_task(t)
        print(f"  {res['task_id']:18s} | passed={res['passed_audit']} | issues={len(res['issues'])}")
        for iss in res["issues"][:3]:
            print(f"    - {iss}")

    # Part B: Criteria Drift + Data Flywheel Promotion
    records = [
        TraceReviewRecord("tr-1", "Export unpaid orders as CSV", "SELECT * FROM orders WHERE paid=false;", True, False, "Missing LIMIT 500 guard on 10M-row table and ignored CSV format request."),
        TraceReviewRecord("tr-2", "Get EU VAT rule", "Standard VAT is 20% in France [doc_4].", True, True, "Accurate & cited."),
        TraceReviewRecord("tr-3", "Compare Q3 revenue vs Q2", "Q3 jumped 42% (estimated).", True, False, "Hallucinated 42% number not in ledger tool output; needs strict grounding check."),
        TraceReviewRecord("tr-4", "Summarize outage ticket", "Concise valid root cause (short).", False, True, "Old rubric over-penalized short accurate summary (false fail)."),
    ]
    align = measure_validator_alignment(records)
    flywheel = promote_to_flywheel_dataset(records)
    print("\nPart B (Who Validates the Validators? Criteria Drift):")
    print(f"  Alignment: agree={align['agreement']} | F1={align['f1']} | false_passes={align['false_pass_count']} | false_fails={align['false_fail_count']}")
    print(f"  Promoted to Flywheel Golden Eval Set ({len(flywheel)} misaligned traces): {[f['id'] for f in flywheel]}")

    # Part C: AutoLibra Metric Induction + tinyBenchmarks
    has_key = bool(os.getenv("GEMINI_API_KEY"))
    critiques = [r.human_critique for r in records if not r.human_pass]
    proposer = _make_gemini_autolibra_proposer() if has_key else None
    metrics = induce_autolibra_metrics(critiques, llm_proposer=proposer)
    print(f"\nPart C (AutoLibra Metric Induction — {'Live Gemini' if has_key else 'Offline Deterministic'}):")
    for m in metrics:
        print(f"  + [{m.metric_name}] {m.check_question}")

    est = tiny_benchmark_estimate(
        anchor_scores={"hard_sql": 0.50, "easy_lookup": 1.0, "multi_hop": 0.75},
        anchor_weights={"hard_sql": 0.50, "easy_lookup": 0.20, "multi_hop": 0.30},
    )
    print(f"\n  tinyBenchmarks weighted score estimate across 3 anchors: {est:.3f}")


if __name__ == "__main__":
    run_demo()
