# Challenge 02-01 · Confidence-Threshold Router & Clarify Fallback

> **Domain:** Support / Order Triage · **Builds on:** [main.py](main.py)

## Why This Matters

In [main.py](main.py), `confidence` is printed and thrown away — a query with `confidence=0.35` gets routed to the wrong team just as confidently as `confidence=0.98`.

## Your Mission

1. Replace raw `json.loads` with Pydantic `.with_structured_output(RouteDecision)` (`Literal["customer_support", "technical_support", "sales", "general"]`, `confidence: float`, `clarifying_question: str | None`).
2. Add a **Confidence Gate (`MIN_CONFIDENCE = 0.75`)**: when `confidence < 0.75` or a query spans two conflicting intents (e.g., `"My invoice double-charged me AND the webhook SDK throws 500"`), route to a `clarify` / `multi_route` handler instead of guessing one bucket.
3. Test with 2 clear queries, 1 ambiguous query, and 1 multi-intent query, asserting the gate behavior on each.
