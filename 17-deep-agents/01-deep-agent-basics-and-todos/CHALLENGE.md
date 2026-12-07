# Challenge 17-01 · Long-Horizon Plan Adaptation When Mid-Run Tests Fail

> **Domain:** Repo Migration Planner · **Builds on:** [main.py](main.py)

## Why This Matters

Real migrations never go smoothly on the first try: Step 2 passes linting, then Step 3's integration test blows up because of a missed dependency or breaking Pydantic v2 change. A great DeepAgent **re-writes its `todos` mid-run**—adding diagnostic/rollback tasks rather than blindly marking the failed step `completed`!

## Your Mission

1. **Inject a Mid-Run Test Failure:**
   - Make `run_smoke_tests` fail on the first invocation for `orders_api.py` (`FAIL: ValidationError — deprecated @validator still present in orders_api.py`).
   - Add a `fix_validator_syntax(module_name: str)` tool that converts `@validator` -> `@field_validator`, after which `run_smoke_tests` passes!
2. **Observe & Assert Plan Rewriting (`write_todos`):**
   - Stream `agent.stream(..., stream_mode="updates")` and collect every `write_todos` snapshot across the run.
   - Assert that:
     - Initial `todos` did *not* anticipate the extra fix step.
     - After `run_smoke_tests` failed, the agent invoked `write_todos` again to add/update a remediation step before re-running tests and marking all items `completed`!
