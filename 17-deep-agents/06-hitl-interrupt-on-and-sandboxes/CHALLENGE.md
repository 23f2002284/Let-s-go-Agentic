# Challenge 17-06 · Intercept Risky Edit, Modify Args via Human `edit`, and Verify Tests

> **Domain:** Guarded Autonomous Code Fixer · **Builds on:** [main.py](main.py)

## Why This Matters

In production coding agents, operators often want a **two-rule guardrail**:
1. Let `edit_file` pass after human review — or **fix a sloppy `edit_file` `new_string`** directly via `"edit"` before it hits disk (e.g., stripping an insecure `eval(...)` or adding missing type hints).
2. Switch from `"batched"` interrupts to `"per_call"` mode (or test multi-tool-call batches) and enforce an automated allowlist on `execute` commands.

## Your Mission

1. **Multi-File Bug + Risky Quick-Fix Trap:**
   - Seed a 2-file workspace where the naive fix involves an unsafe shortcut (e.g., editing `test_math_utils.py` instead of `math_utils.py`, or running `pytest --no-header -q`).
   - Configure `interrupt_on={"edit_file": {"allowed_decisions": ["approve", "edit", "reject"]}, "execute": True}`.
2. **Intercept & Rewrite `edit_file` Arguments via `"edit"`:**
   - If the agent ever proposes `edit_file` on `test_math_utils.py`, reject it (`"reject"` with `"Never weaken tests — fix math_utils.py instead!"`).
   - When it edits `math_utils.py`, intercept via `"edit"` to inject a docstring (`'''Return the sum of a and b.'''`) into `new_string` before applying!
3. **Verify Final Disk State + `pytest` Exit Code:**
   - Approve `execute` running `python -m pytest -v`, assert `1 passed`, and verify `math_utils.py` on disk contains both the bug fix AND your injected docstring.
