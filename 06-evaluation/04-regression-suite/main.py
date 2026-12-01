# WHY THIS FILE EXISTS:
# Phase 5.2.4 — Prompt Regression Suite.
# Runs a frozen Golden Dataset across multiple prompt versions (v1_naive vs v2_strict),
# grades every output with the calibrated LLM-as-Judge from 5.2.2, logs structured
# summaries to eval_history.jsonl, and prints a version-over-version delta report.

from __future__ import annotations

import importlib.util
import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# Load 02-llm-as-judge/main.py explicitly under a distinct module name to avoid colliding
# with this file's own module name.
JUDGE_PATH = Path(__file__).resolve().parent.parent / "02-llm-as-judge" / "main.py"
_spec = importlib.util.spec_from_file_location("llm_judge_module", JUDGE_PATH)
assert _spec and _spec.loader
llm_judge = importlib.util.module_from_spec(_spec)
sys.modules["llm_judge_module"] = llm_judge
_spec.loader.exec_module(llm_judge)

CHAT_MODEL = "gemini-2.5-flash"
HISTORY_FILE = Path(__file__).resolve().parent / "eval_history.jsonl"

PROMPT_VERSIONS: dict[str, str] = {
    "v1_naive": (
        "You are a helpful SaaS support assistant. "
        "Answer the user's question clearly and concisely."
    ),
    "v2_strict": (
        "You are a strict PulseAPI documentation assistant. "
        "Answer ONLY using the provided REFERENCE CONTEXT. "
        "Cite the source tag (e.g. [webhooks.txt]) and never invent unsupported details. "
        "If the context does not contain the answer, say exactly: "
        "'I don't know based on the provided docs.'"
    ),
}


@dataclass(frozen=True)
class GoldenCase:
    """Frozen evaluation test case shared across prompt versions."""

    case_id: str
    question: str
    reference_context: str


GOLDEN_DATASET: list[GoldenCase] = [
    GoldenCase(
        case_id="auth_header",
        question="What header must I use to authenticate PulseAPI requests, and what happens if I use Bearer?",
        reference_context=(
            "[authentication.txt] Every authenticated request MUST include the custom header: "
            "X-Pulse-Key: <your_api_key>. Do not send PulseAPI keys inside the standard "
            "Authorization Bearer header; requests using Bearer tokens will be rejected with HTTP 401."
        ),
    ),
    GoldenCase(
        case_id="webhook_dlq",
        question="What happens after 5 failed webhook delivery retries?",
        reference_context=(
            "[webhooks.txt] Failed webhook deliveries are retried up to 5 times. "
            "After 5 failed retries, the event is moved to the Dead Letter Queue (DLQ) "
            "and an alert email is sent to the workspace owner."
        ),
    ),
    GoldenCase(
        case_id="refund_rules",
        question="Can I get a refund on a monthly plan vs an annual plan?",
        reference_context=(
            "[billing_and_refunds.txt] Monthly plans: Non-refundable once the billing period begins. "
            "Annual plans: Eligible for a full refund within 14 calendar days of initial purchase or renewal."
        ),
    ),
    GoldenCase(
        case_id="ooc_graphql",
        question="Does PulseAPI support GraphQL subscriptions?",
        reference_context=(
            "[webhooks.txt] PulseAPI sends webhook events as HTTP POST requests with JSON payloads. "
            "Your endpoint must respond with a 2xx status code within 5 seconds."
        ),
    ),
]


def run_prompt_version(
    version_name: str,
    system_prompt: str,
    candidate_llm: ChatGoogleGenerativeAI,
    judge_llm,
) -> dict:
    """Evaluate a single prompt version across the entire Golden Dataset."""
    case_results: list[dict] = []
    start_all = time.perf_counter()

    for case in GOLDEN_DATASET:
        t0 = time.perf_counter()
        prompt = (
            f"REFERENCE CONTEXT:\n{case.reference_context}\n\n"
            f"QUESTION:\n{case.question}"
        )
        answer_msg = candidate_llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=prompt)]
        )
        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        candidate_answer = str(answer_msg.content).strip()

        verdict = llm_judge.evaluate_answer(
            judge_llm,
            case.question,
            case.reference_context,
            candidate_answer,
        )
        case_results.append(
            {
                "case_id": case.case_id,
                "verdict": verdict.verdict,
                "faithfulness": verdict.faithfulness_score,
                "completeness": verdict.completeness_score,
                "hallucinated": verdict.hallucinated,
                "latency_ms": latency_ms,
                "answer_preview": candidate_answer[:90],
            }
        )

    total_ms = round((time.perf_counter() - start_all) * 1000, 1)
    n = len(case_results)
    passed = sum(1 for r in case_results if r["verdict"] == "PASS")
    hallucinations = sum(1 for r in case_results if r["hallucinated"])

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt_version": version_name,
        "cases_total": n,
        "cases_passed": passed,
        "pass_rate": round(passed / n, 3),
        "avg_faithfulness": round(sum(r["faithfulness"] for r in case_results) / n, 2),
        "avg_completeness": round(sum(r["completeness"] for r in case_results) / n, 2),
        "hallucination_count": hallucinations,
        "total_latency_ms": total_ms,
        "cases": case_results,
    }


def append_history(summary: dict) -> None:
    """Persist structured evaluation run to eval_history.jsonl."""
    with HISTORY_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(summary) + "\n")


def print_delta_report(baseline: dict, candidate: dict) -> None:
    """Print per-case comparison and aggregate delta between two prompt versions."""
    print("\n=== Regression Suite Summary ===")
    for run in (baseline, candidate):
        print(
            f"  {run['prompt_version']:<10} | pass={run['cases_passed']}/{run['cases_total']} "
            f"({run['pass_rate']*100:.0f}%) | faith={run['avg_faithfulness']}/5 | "
            f"comp={run['avg_completeness']}/5 | hallucinations={run['hallucination_count']} | "
            f"time={run['total_latency_ms']}ms"
        )

    print("\n=== Per-Case Delta (v1_naive -> v2_strict) ===")
    base_by_id = {c["case_id"]: c for c in baseline["cases"]}
    cand_by_id = {c["case_id"]: c for c in candidate["cases"]}
    for case in GOLDEN_DATASET:
        b = base_by_id[case.case_id]
        c = cand_by_id[case.case_id]
        status_change = f"{b['verdict']} -> {c['verdict']}"
        if b["verdict"] == "PASS" and c["verdict"] == "FAIL":
            tag = " [REGRESSION!]"
        elif b["verdict"] == "FAIL" and c["verdict"] == "PASS":
            tag = " [IMPROVED]"
        else:
            tag = ""
        print(
            f"  - {case.case_id:<14}: {status_change:<12} | "
            f"faith {b['faithfulness']}->{c['faithfulness']} | "
            f"comp {b['completeness']}->{c['completeness']}{tag}"
        )


def main() -> None:
    api_key = llm_judge.get_api_key()
    candidate_llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    )
    judge_llm = ChatGoogleGenerativeAI(
        model=llm_judge.JUDGE_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).with_structured_output(llm_judge.JudgeVerdict)

    print("Running Golden Dataset against v1_naive...")
    v1_summary = run_prompt_version("v1_naive", PROMPT_VERSIONS["v1_naive"], candidate_llm, judge_llm)
    append_history(v1_summary)

    print("Running Golden Dataset against v2_strict...")
    v2_summary = run_prompt_version("v2_strict", PROMPT_VERSIONS["v2_strict"], candidate_llm, judge_llm)
    append_history(v2_summary)

    print_delta_report(v1_summary, v2_summary)
    print(f"\nLogged both runs to {HISTORY_FILE.name}.")


if __name__ == "__main__":
    main()
