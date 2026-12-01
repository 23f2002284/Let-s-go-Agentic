# Phase 6.1.1 · Structured Outputs (`01-structured-outputs`)

Enforces nested Pydantic structured outputs (`IncidentTriageReport` containing `ActionItem` lists, `Literal` enums, bounded `confidence`, and custom `@field_validator` checks) using `with_structured_output(..., include_raw=True)` so schema violations fail loudly.

## How to Run

```bash
python 11-prompting/01-structured-outputs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Parse unstructured incident alerts into validated `IncidentTriageReport` Pydantic models every single run, raising loudly if `parsing_error` occurs.
2. **What Can Go Wrong:**
   - **Regex/JSON-string parsing:** Manually `json.loads(text)` breaks on markdown fences or trailing text.
   - **Silent `None` on parse fail:** Calling `with_structured_output` without `include_raw=True` hides raw error details.
   - **Over-permissive types:** Using `severity: str` instead of `Literal["critical", "high", "medium", "low"]` lets the LLM invent `"urgent-ish"`.
3. **Success Criteria:**
   - Both alerts parse directly into validated `IncidentTriageReport` instances with typed `ActionItem` entries.

## What We Learned (Observed From Live Run)

- `with_structured_output(IncidentTriageReport, include_raw=True)` returned fully validated nested Pydantic objects (`severity="high"` for Alert 1, `severity="critical"` for Alert 2 exposed key).
- Using `Literal[...]` enums and `@field_validator` guarantees downstream code never receives unexpected strings.
- Self-healing validation retry challenge saved in [CHALLENGE.md](CHALLENGE.md).

