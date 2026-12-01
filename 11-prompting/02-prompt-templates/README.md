# Phase 6.1.2 · Versioned Jinja2 Prompt Templates (`02-prompt-templates`)

Externalizes prompts into versioned `.yaml` specs (`prompts/triage_v1.yaml`, `prompts/triage_v2.yaml`), auto-selects the highest semantic version via `load_prompt`, and renders with Jinja2 `StrictUndefined` so missing template variables fail loudly before calling the LLM.

## How to Run

```bash
python 11-prompting/02-prompt-templates/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Load versioned YAML prompt definitions (`1.0.0`, `2.0.0`), render system/user templates with strict variable checking, and compare outputs cleanly across prompt versions.
2. **What Can Go Wrong:**
   - **Hardcoded prompt strings:** Editing prompts inline inside Python prevents clean diffing, rollback, and A/B testing.
   - **Silent empty substitutions:** Default Jinja2 renders `{{ missing_var }}` as `""` unless `StrictUndefined` is enabled.
   - **String version sorting bug:** `"1.10.0" < "1.2.0"` lexicographically unless parsed as integer tuples.
3. **Success Criteria:**
   - Missing variables raise `UndefinedError`, `load_prompt("incident_triage")` selects `v2.0.0`, and both versions render and run cleanly.

## What We Learned (Observed From Live Run)

- `StrictUndefined` immediately raised `UndefinedError: 'include_owner' is undefined` when a caller forgot a required template variable.
- `v1.0.0` emitted generic 4-bullet text while `v2.0.0` enforced `Severity: CRITICAL`, 2 bullets max, and explicit team ownership without changing any Python code.
- Quest prompt YAML refactor challenge saved in [CHALLENGE.md](CHALLENGE.md).

