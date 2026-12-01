# Challenge 5.12: Attach `CostTrackerCallback` to Quest 5 + `.jsonl` Export

> Saved for later — complete after finishing the core modules!
> (Maps directly to Phase 5.4's Challenge in `MASTER_PLAN.md`!)

## Your Mission

1. Import `CostAndLatencyCallback` from `08-observability/02-custom-callbacks/main.py` and attach it to your **Quest 5 Plan-and-Solve agent** (`02-agent-patterns/02-plan-and-solve/main.py`).
2. Add an `export_jsonl(path)` method to the callback so every completed run appends `{timestamp, question, steps, total_input_tokens, total_output_tokens, total_cost_usd}` to `quest5_costs.jsonl`.
3. Run 3 different tasks on Quest 5 and compare how planning complexity impacts token spend!
