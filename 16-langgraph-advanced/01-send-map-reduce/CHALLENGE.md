# Challenge 16-01 · Dynamic N-File Security + Complexity Audit Map-Reduce

> **Domain:** Multi-File Codebase Auditor · **Builds on:** [main.py](main.py)

## Why This Matters

Real repo auditors don't hardcode 4 file paths — they walk arbitrary directories, compute deterministic AST metrics (line count, cyclomatic complexity, dangerous imports) *before* spending LLM tokens, and fan out parallel `Send` workers only on files that cross a risk or complexity threshold.

## Your Mission

1. **Dynamic Directory Discovery + Deterministic AST Pre-Filter:**
   - Walk any target directory (e.g., `09-real-tools/` or `10-security/`) using `Path.rglob("*.py")`.
   - Parse each file with Python's `ast` module to record `{function_count, max_nesting_depth, uses_subprocess_or_eval}` deterministically.
2. **Two-Pass Conditional `Send` Fan-Out:**
   - Files with `uses_subprocess_or_eval=True` or `max_nesting_depth >= 4` get fanned out via `Send("deep_security_audit", ...)`.
   - Clean low-complexity files get fanned out to a lightweight `Send("quick_lint_summary", ...)` worker!
3. **Bounded Concurrency + Empty-Dir Guard:**
   - Pass `config={"max_concurrency": 3}` at `app.invoke(...)` to prevent Gemini `429` spikes on large repos, and assert that pointing at an empty directory routes cleanly to `reduce_report` with zero worker failures.
