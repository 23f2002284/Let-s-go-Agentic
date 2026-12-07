# Challenge 15-05 · Dynamic Schema Escalation (Simple → Detailed Audit) via Middleware

> **Domain:** Contract & Invoice Extraction · **Builds on:** [main.py](main.py)

## Why This Matters

In [main.py](main.py), schema escalation inspects the initial prompt text before turn 1. In real pipelines, the agent often discovers risk *mid-run* via a tool call (e.g. `lookup_vendor_risk(vendor)` returns `high_risk=True` or `unverified_bank_change=True`), requiring the final output schema to escalate from `SimpleInvoice` to `DetailedContractAudit` before the final response!

## Your Mission

1. **Add a Vendor Risk Lookup Tool:**
   - Create `@tool def lookup_vendor_risk(vendor_name: str) -> str` returning JSON (`{"vendor": ..., "risk_tier": "low" | "high", "flags": [...]}`).
2. **Tool-Triggered Mid-Run Schema Escalation (`@wrap_model_call`):**
   - Inside `@wrap_model_call`, inspect `request.messages` (specifically any `ToolMessage` emitted by `lookup_vendor_risk`).
   - Whenever `"high"` risk or `"bank_change"` appears in a `ToolMessage`, dynamically call `request.override(response_format=ToolStrategy(DetailedContractAudit))` — even if the initial prompt looked like a routine invoice!
3. **Verification:**
   - Run the same compiled agent on:
     - Vendor A (`"CloudScale"` -> `risk_tier="low"`) -> verify `isinstance(res["structured_response"], SimpleInvoice)`.
     - Vendor B (`"ShadowSupply"` -> `risk_tier="high"`) -> verify `isinstance(res["structured_response"], DetailedContractAudit)` with `risk_flags` populated.
