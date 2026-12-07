# Lesson 17-06 · Per-Tool `interrupt_on` (`approve` / `edit` / `reject`) & Sandbox `execute`

> **Domain:** Guarded Autonomous Code Fixer · **Concepts:** `LocalShellBackend(virtual_mode=True)`, `execute` Sandbox Tool, `interrupt_on`, `HumanInTheLoopMiddleware` (`approve` / `edit` / `reject`), `Command(resume={"decisions": [...]})`

Demonstrates DeepAgents' **guarded autonomous coding loop**. By combining `LocalShellBackend(root_dir=SANDBOX_DIR, virtual_mode=True)` with `interrupt_on={"edit_file": True, "write_file": True, "execute": True}` and `checkpointer=MemorySaver()`:
- Read-only exploration (`ls`, `read_file`, `grep`) runs autonomously with zero friction.
- Every file mutation (`edit_file`, `write_file`) and shell execution (`execute`) pauses at a structured `HITLRequest` interrupt, allowing a human or policy controller to **`approve`**, **`edit`** tool arguments in flight (e.g., tightening a `pytest` command), or **`reject`** with feedback.

## Files

- `main.py` — Seeds a buggy `math_utils.py` + `test_math_utils.py` inside `sandbox_workspace/`, runs a DeepAgent fixer that hits `interrupt_on` gates across two scenarios (`approve` + `edit` to pass `pytest`, plus `reject` on a risky deletion request).
- `CHALLENGE.md` — Unsolved follow-up challenge for intercepting risky edits, modifying arguments via `"edit"`, and verifying test pass inside a sandbox.

## How to Run

```bash
python 17-deep-agents/06-hitl-interrupt-on-and-sandboxes/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Gate `edit_file`, `write_file`, and `execute` via `interrupt_on`, inspect each `HITLRequest` payload (`action_requests`), exercise all three decision types (`approve`, `edit`, `reject`) via `Command(resume={"decisions": [...]})`, and verify `pytest` passes inside `sandbox_workspace/`.
2. **What Can Go Wrong:**
   - **Omitting `checkpointer=` when setting `interrupt_on=`:** `HumanInTheLoopMiddleware` relies on LangGraph `interrupt()`; without a checkpointer, `Command(resume=...)` cannot resume the paused turn.
   - **Wrong decision count in `batched` mode:** When an agent proposes 2 gated tool calls in one model turn (`len(action_requests) == 2`), `decisions` MUST contain 2 matching entries in positional order!
   - **Unrestricted host shell execution (`inherit_env=True` or no `virtual_mode`):** Always keep `virtual_mode=True` and `inherit_env=False` (or minimal env) on `LocalShellBackend` — and use Docker/remote sandboxes (`LangSmithSandbox` / container runner) for untrusted code.
3. **Success Criteria:**
   - Scenario 1 reads `math_utils.py` without interrupts, pauses on `edit_file` (`approve`), pauses on `execute` (`edit` command to `python -m pytest -v`), and finishes with `1 passed`.
   - Scenario 2 pauses on a risky deletion `execute` request, receives `{"type": "reject", "message": ...}`, and aborts safely without modifying `sandbox_workspace/`.

## What We Learned (Observed From Live Run)

- **All three `HumanInTheLoopMiddleware` decisions verified live:** Read-only `read_file` calls ran uninterrupted; `edit_file` paused for `approve`; `execute({'command': 'pytest'})` paused and was rewritten via `edit` to `'python -m pytest -v'`; and `execute({'command': 'rm test_math_utils.py'})` was blocked via `reject` (`test_math_utils.py still exists: True`).
- **`LocalShellBackend` + `inherit_env=True` on Windows:** Leaving `inherit_env=False` strips `PATH` so `python` / `pytest` cannot be resolved; scoping `LocalShellBackend(root_dir=SANDBOX_DIR, virtual_mode=True, timeout=30, inherit_env=True)` keeps file edits sandboxed while letting Python/pytest execute cleanly.
- Intercept risky edits & inject docstrings via `"edit"` challenge saved in [CHALLENGE.md](CHALLENGE.md).
