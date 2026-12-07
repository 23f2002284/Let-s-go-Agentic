# Lesson 15-05 · Structured Output Strategies (`ProviderStrategy` vs `ToolStrategy` & Dynamic Schema Upgrade)

> **Domain:** Contract & Invoice Extraction · **Concepts:** `ProviderStrategy`, `ToolStrategy`, Pydantic `@model_validator` Error Recovery (`handle_errors=True`), Dynamic `request.override(response_format=...)`

Demonstrates LangChain v1+'s two structured output engines inside `create_agent(...)` and how middleware upgrades schemas dynamically at runtime:
1. **`ProviderStrategy`:** Uses the LLM provider's native constrained-decoding JSON schema (`response_schema`) for zero-tool-overhead extraction.
2. **`ToolStrategy`:** Binds the target Pydantic schema as a synthetic output tool with `handle_errors=True`, so any Pydantic `@model_validator` failure automatically feeds back to the model for self-correction — and works across providers without native schema decoding.
3. **Dynamic Schema Upgrade (`@wrap_model_call`):** Inspects the incoming document / `ExtractionContext` and calls `request.override(response_format=...)` to swap `SimpleInvoice` for `DetailedContractAudit` on high-risk or legal-clause documents.

## Files

- `main.py` — Runs 3 Contract & Invoice Extraction scenarios comparing `ProviderStrategy`, `ToolStrategy` (with a line-item sum `@model_validator`), and middleware-driven dynamic schema escalation.
- `CHALLENGE.md` — Unsolved follow-up challenge for building a conditional escalation middleware (`Simple -> Detailed Audit`) triggered mid-run by tool observations.

## How to Run

```bash
python 15-langchain-v1-harness/05-structured-output-strategies/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Extract typed Pydantic objects via `ProviderStrategy` and `ToolStrategy`, recover automatically from Pydantic business-rule validation errors, and dynamically upgrade `response_format` inside `@wrap_model_call`.
2. **What Can Go Wrong:**
   - **Assuming `ProviderStrategy` validates Python `@model_validator` cross-field math natively:** Provider-side JSON schema checks types/required fields, *not* custom Python invariants like `sum(line_items) == total_usd`. Combine `ToolStrategy(handle_errors=True)` or post-validation when business math must self-correct.
   - **Passing raw Pydantic classes inside `request.override(response_format=...)` without checking `ToolStrategy`/`ProviderStrategy`:** Always wrap upgraded schemas explicitly (`ToolStrategy(DetailedSchema)` or `ProviderStrategy(DetailedSchema)`).
   - **Forgetting `structured_response` key:** `create_agent(..., response_format=...)` places the validated Pydantic instance under `result["structured_response"]`, not `result["messages"][-1]`.
3. **Success Criteria:**
   - Part 1 returns a valid `SimpleInvoice` via `ProviderStrategy`.
   - Part 2 returns a `ValidatedInvoice` via `ToolStrategy` whose line items sum exactly to `total_usd`.
   - Part 3 uses one compiled agent to return `SimpleInvoice` on a routine `$450` SaaS invoice and dynamically upgrades to `DetailedContractAudit` on a `$42,000` MSA renewal with indemnity terms.

## What We Learned (Observed From Live Run)

- **`ToolStrategy` requires upfront Union registration:** Calling `request.override(response_format=ToolStrategy(DetailedContractAudit))` when the agent was compiled with only `ToolStrategy(SimpleInvoice)` raised `ValueError` because `ToolNode` compiles output tool handlers at build time. Declaring `ToolStrategy(SimpleInvoice | DetailedContractAudit)` upfront and narrowing inside `@wrap_model_call` resolved it cleanly.
- **`ProviderStrategy` vs `ToolStrategy`:** `ProviderStrategy` enforced `SimpleInvoice` natively via Gemini schema decoding, while `ToolStrategy(ValidatedInvoice, handle_errors=True)` verified cross-field line-item sums (`$1,500.00 == $1,500.00`) via Pydantic `@model_validator`.
- Tool-triggered mid-run schema escalation challenge saved in [CHALLENGE.md](CHALLENGE.md).
