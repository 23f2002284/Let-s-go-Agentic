# Challenge 01-01 · Multi-Currency Expense Parser & Bad-Arg Recovery

> **Domain:** FinOps · **Builds on:** [main.py](main.py)

## Why This Matters

Real-world tool-calling agents rarely fail on happy paths — they fail when an LLM passes bad types (`amount=-50`, unknown currency `"XYZ"`) or needs to chain two tools across multiple turns.

## Your Mission

1. Replace `get_current_weather` (or add alongside it) two FinOps tools using Pydantic `args_schema`:
   - `convert_currency(amount: float, from_ccy: Literal["USD", "EUR", "INR", "GBP"], to_ccy: Literal["USD", "EUR", "INR", "GBP"]) -> str`
   - `record_expense(merchant: str, amount_usd: float, category: Literal["travel", "software", "meals"]) -> str`
2. Add validation so `amount <= 0` returns a structured `"ToolError: amount must be positive"` string instead of crashing the script.
3. Test with a multi-tool request (`"Log a €120 team dinner at Bistro Nine and a $45 Figma seat"`) and verify the agent converts EUR → USD first, then records both expenses cleanly.
