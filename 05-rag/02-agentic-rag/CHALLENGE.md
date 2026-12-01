# Challenge 5.2: Multi-Hop Reasoning & Query Rewriting

> Saved for later — complete after finishing the core modules!

## Why This Matters

Right now our Agentic RAG tests only needed **1 search round** because the user's words matched the docs' vocabulary (`"key rotation"`, `"webhook delivery"`). Real users use vague or indirect phrasing, or ask **multi-hop** questions that require combining a retrieved fact with a calculation or a second lookup.

## Your Mission (2 Upgrades)

1. **Query Rewriting on Weak Results ([main.py](main.py)):**
   Ask a query that uses *different terminology* from the docs, e.g.:
   `"How long does my old API credential keep working after I swap it, and how many times will PulseAPI try resending a dropped callback?"`
   - Inspect the distance scores of round 1.
   - Update `search_pulseapi_docs` to warn the agent when all returned chunks have high distance (e.g., `> 0.35`), nudging it to rewrite the query with synonyms in round 2.
2. **Add a `calculate_overage_cost` Tool:**
   Give the agent a second `@tool` (`calculate_overage_cost(events_used: int, plan_limit: int, rate_per_event: float) -> str`), then ask:
   `"I'm on the Starter plan and sent 310,000 events this month. What is my total bill on the 1st?"`
   - Verify the agent retrieves the Starter plan price + limit + overage rate from `billing_and_refunds.txt`, then calls the math tool to compute `$29 + (60,000 * $0.002) = $149.00` instead of doing mental math!
