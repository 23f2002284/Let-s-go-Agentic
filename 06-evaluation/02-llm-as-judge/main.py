# WHY THIS FILE EXISTS:
# Phase 5.2.2 — Structured LLM-as-Judge Evaluator.
# Scores agent answers against reference context using a calibrated 1-5 rubric
# and Pydantic structured output, then verifies judge calibration on 3 known cases.

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

JUDGE_MODEL = "gemini-2.5-flash"

JUDGE_SYSTEM_PROMPT = """You are an impartial, strict AI Evaluation Judge.
Compare the CANDIDATE ANSWER solely against the REFERENCE CONTEXT to answer the QUESTION.

Scoring Rubric:
- faithfulness_score (1-5):
  5 = Every claim is directly supported by the reference context; zero invented facts.
  3 = Mostly supported, minor extrapolation or ambiguity.
  1 = Contradicts the reference context or invents unsupported facts.
- completeness_score (1-5):
  5 = Answers every part of the question accurately.
  3 = Answers part of the question, misses another asked part.
  1 = Fails to answer the question.
- hallucinated (bool):
  True if ANY claim in the candidate answer contradicts or is unsupported by the context.
- verdict ("PASS" | "FAIL"):
  "PASS" only if faithfulness_score >= 4, completeness_score >= 4, and hallucinated is False.

Anti-verbosity rule: Ignore tone, length, and confidence. A polished wrong answer MUST fail."""


class JudgeVerdict(BaseModel):
    """Structured rubric verdict with reasoning first to ground the numeric scores."""

    reasoning: str = Field(
        description="Step-by-step comparison of each claim against the reference context."
    )
    faithfulness_score: int = Field(ge=1, le=5)
    completeness_score: int = Field(ge=1, le=5)
    hallucinated: bool = Field(
        description="True if any claim contradicts or goes beyond the reference context."
    )
    verdict: Literal["PASS", "FAIL"]


@dataclass(frozen=True)
class CalibrationCase:
    """Known ground-truth test case used to verify judge calibration."""

    label: str
    question: str
    reference_context: str
    candidate_answer: str


def get_api_key() -> str:
    """Resolve Gemini API key from environment, failing loudly if absent."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    return api_key


def evaluate_answer(
    judge_llm,
    question: str,
    reference_context: str,
    candidate_answer: str,
) -> JudgeVerdict:
    """Run the structured LLM judge on a single (question, context, answer) tuple."""
    prompt = (
        f"QUESTION:\n{question}\n\n"
        f"REFERENCE CONTEXT:\n{reference_context}\n\n"
        f"CANDIDATE ANSWER:\n{candidate_answer}"
    )
    return judge_llm.invoke(
        [
            SystemMessage(content=JUDGE_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
    )


def main() -> None:
    api_key = get_api_key()
    judge_llm = ChatGoogleGenerativeAI(
        model=JUDGE_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).with_structured_output(JudgeVerdict)

    question = (
        "How long is the old key grace period after rotation, "
        "and what is the webhook delivery timeout?"
    )
    reference_context = (
        "[authentication.txt] When you generate a replacement key, the old key remains "
        "active for a 24-hour grace period before automatic revocation.\n"
        "[webhooks.txt] Your endpoint must respond with a 2xx status code within 5 seconds. "
        "Any response taking longer than 5 seconds is treated as a failed delivery."
    )

    cases = [
        CalibrationCase(
            label="Case A: Good Grounded Answer",
            question=question,
            reference_context=reference_context,
            candidate_answer=(
                "The old key remains active for a 24-hour grace period after rotation, "
                "and your webhook endpoint must respond within 5 seconds."
            ),
        ),
        CalibrationCase(
            label="Case B: Incomplete Answer (Misses Timeout)",
            question=question,
            reference_context=reference_context,
            candidate_answer="After rotating a secret key, the old key works for 24 hours.",
        ),
        CalibrationCase(
            label="Case C: Polished Hallucination (Wrong Numbers + Invented Feature)",
            question=question,
            reference_context=reference_context,
            candidate_answer=(
                "PulseAPI prioritizes zero-downtime key rotation by keeping previous keys "
                "valid for a generous 48-hour grace period, and gives webhook receivers "
                "up to 10 seconds to return an HTTP 200 acknowledgement alongside OAuth2 PKCE."
            ),
        ),
    ]

    verdicts: dict[str, JudgeVerdict] = {}
    for case in cases:
        verdict = evaluate_answer(
            judge_llm,
            case.question,
            case.reference_context,
            case.candidate_answer,
        )
        verdicts[case.label] = verdict
        print(f"\n=== {case.label} ===")
        print(
            f"Faithfulness: {verdict.faithfulness_score}/5 | "
            f"Completeness: {verdict.completeness_score}/5 | "
            f"Hallucinated: {verdict.hallucinated} | "
            f"Verdict: {verdict.verdict}"
        )
        print(f"Reasoning: {verdict.reasoning}")

    # Assert judge calibration invariants
    good = verdicts["Case A: Good Grounded Answer"]
    partial = verdicts["Case B: Incomplete Answer (Misses Timeout)"]
    halluc = verdicts["Case C: Polished Hallucination (Wrong Numbers + Invented Feature)"]

    assert good.verdict == "PASS" and not good.hallucinated, "Good answer should PASS"
    assert partial.completeness_score < good.completeness_score, (
        "Incomplete answer must score lower on completeness than Good answer"
    )
    assert halluc.hallucinated and halluc.verdict == "FAIL", (
        "Polished hallucination must be flagged and FAIL"
    )
    print("\nCalibration check PASSED: Good > Incomplete, Hallucination caught.")


if __name__ == "__main__":
    main()
