# Phase 5.2.1 · Unit Testing Agent Tools (`01-unit-testing-tools`)

Deterministic `pytest` unit test suite for `@tool` functions — running completely offline in under 1 second with **0 LLM calls**.

## Files

- `tools.py` — Three single-responsibility `@tool` functions (`calculate_overage_cost`, `lookup_workspace_plan`, `read_doc_snippet`) with strict validation and clean test seams.
- `test_tools.py` — Offline `pytest` suite testing LLM schema/docstring contracts, math boundaries, mocked API lookups, and path-traversal guards.

## How to Run

```bash
pytest 06-evaluation/01-unit-testing-tools/ -v
```

## Senior Engineer Contract

1. **Job Contract:** Verify every agent `@tool` works deterministically across happy paths, edge inputs, error paths, mocked I/O, and LLM-facing schema/docstring contracts without making any live network or LLM calls.
2. **What Can Go Wrong:**
   - Tests accidentally call real APIs or LLMs (slow, flaky, non-deterministic).
   - Putting test dependencies (like `base_dir` or `client`) directly in `@tool` parameters leaks internal arguments into the LLM's JSON schema.
   - Refactors silently drop docstrings or change argument names, degrading agent tool-calling accuracy.
3. **Success Criteria:**
   - `pytest 06-evaluation/01-unit-testing-tools/` passes 100% of tests offline in `< 1s`.
   - Path traversal (`../`) and invalid arguments fail loudly with explicit exceptions rather than returning `None`.
