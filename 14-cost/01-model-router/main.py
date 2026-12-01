# WHY THIS FILE EXISTS:
# Phase 6.4.1 — Complexity-Based Model Router.
# Routes incoming tasks by reasoning complexity: simple lookups/formatting go to
# gemini-2.5-flash (fast, cheap), while multi-step architecture/trade-off design
# goes to gemini-2.5-pro, measuring actual token spend vs an all-Pro baseline.

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

FLASH_MODEL = "gemini-2.5-flash"
PRO_MODEL = "gemini-3.1-pro-preview"

# Reference pricing in USD per 1M tokens.
PRICING_PER_1M = {
    FLASH_MODEL: {"input": 0.15, "output": 0.60},
    PRO_MODEL: {"input": 1.25, "output": 10.00},
}


class RouteDecision(BaseModel):
    """Structured routing decision emitted by the lightweight router model."""

    complexity: Literal["SIMPLE", "COMPLEX"]
    rationale: str = Field(description="One-sentence reason for SIMPLE vs COMPLEX.")


@dataclass(frozen=True)
class RoutedResult:
    """Telemetry and output for one routed query."""

    query: str
    complexity: str
    chosen_model: str
    latency_ms: float
    in_tokens: int
    out_tokens: int
    actual_cost_usd: float
    all_pro_cost_usd: float
    answer_preview: str


def estimate_cost(model: str, in_tok: int, out_tok: int) -> float:
    rates = PRICING_PER_1M[model]
    return (in_tok * rates["input"] + out_tok * rates["output"]) / 1_000_000


def route_and_answer(
    router_llm,
    flash_llm: ChatGoogleGenerativeAI,
    pro_llm: ChatGoogleGenerativeAI,
    query: str,
) -> RoutedResult:
    """Classify query complexity with Flash, then dispatch to Flash or Pro."""
    decision: RouteDecision = router_llm.invoke(
        [
            SystemMessage(
                content=(
                    "Classify the query complexity:\n"
                    "- SIMPLE: factual lookup, short format conversion, single-step Q&A.\n"
                    "- COMPLEX: multi-constraint system design, security threat modeling, trade-off analysis."
                )
            ),
            HumanMessage(content=query),
        ]
    )

    chosen_model = FLASH_MODEL if decision.complexity == "SIMPLE" else PRO_MODEL
    worker = flash_llm if chosen_model == FLASH_MODEL else pro_llm

    t0 = time.perf_counter()
    reply = worker.invoke(
        [
            SystemMessage(content="Answer concisely and accurately (max 5 bullets)."),
            HumanMessage(content=query),
        ]
    )
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)

    usage = getattr(reply, "usage_metadata", None) or {}
    in_tok = int(usage.get("input_tokens", 0))
    out_tok = int(usage.get("output_tokens", 0))

    actual_cost = estimate_cost(chosen_model, in_tok, out_tok)
    all_pro_cost = estimate_cost(PRO_MODEL, in_tok, out_tok)

    return RoutedResult(
        query=query,
        complexity=decision.complexity,
        chosen_model=chosen_model,
        latency_ms=latency_ms,
        in_tokens=in_tok,
        out_tokens=out_tok,
        actual_cost_usd=actual_cost,
        all_pro_cost_usd=all_pro_cost,
        answer_preview=str(reply.content).strip().replace("\n", " ")[:90],
    )


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    flash_llm = ChatGoogleGenerativeAI(model=FLASH_MODEL, google_api_key=api_key, temperature=0)
    pro_llm = ChatGoogleGenerativeAI(model=PRO_MODEL, google_api_key=api_key, temperature=0)
    router_llm = flash_llm.with_structured_output(RouteDecision)

    queries = [
        "What HTTP status code means Too Many Requests?",
        "Convert 250,000 events into thousands.",
        (
            "Design a multi-region active-active webhook retry architecture for payment events "
            "that preserves idempotency, guards against HMAC replay attacks, and caps DLQ blast radius."
        ),
        (
            "Compare semantic caching vs exact prompt caching for a multi-tenant agent handling PII "
            "and propose a tenant-safe cache eviction and invalidation design."
        ),
    ]

    print("=== Phase 6.4.1: Complexity-Based Model Router ===")
    results: list[RoutedResult] = []
    for q in queries:
        res = route_and_answer(router_llm, flash_llm, pro_llm, q)
        results.append(res)
        print(
            f"\n[{res.complexity:<7} -> {res.chosen_model:<16}] ({res.latency_ms}ms | "
            f"in={res.in_tokens}, out={res.out_tokens} | actual=${res.actual_cost_usd:.6f} "
            f"vs Pro=${res.all_pro_cost_usd:.6f})"
        )
        print(f"  Q: {res.query[:75]}...")
        print(f"  A: {res.answer_preview}...")

    total_actual = sum(r.actual_cost_usd for r in results)
    total_pro = sum(r.all_pro_cost_usd for r in results)
    savings_pct = ((total_pro - total_actual) / total_pro * 100) if total_pro > 0 else 0.0
    print(
        f"\nTOTAL: routed=${total_actual:.6f} vs all-Pro=${total_pro:.6f} "
        f"(saved {savings_pct:.1f}%)"
    )
    assert any(r.chosen_model == FLASH_MODEL for r in results)
    assert any(r.chosen_model == PRO_MODEL for r in results)


if __name__ == "__main__":
    main()
