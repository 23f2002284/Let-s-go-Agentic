# PR Audit 00 — Spot the 3 Bugs Before Running Tests!

An AI assistant generated [buggy_graph.py](./buggy_graph.py) for ClaimFlow Desk `v0`. It compiles cleanly with zero syntax errors.

## Your Job (Senior Reviewer Mode)

1. Read `buggy_graph.py` carefully **before** running `test_audit.py`.
2. Write down the **3 subtle LangGraph bugs** you spot and explain how each fails in real life.
3. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/00-linear-stategraph/pr_audit/test_audit.py" -v
   ```
4. Fix `buggy_graph.py` until all tests pass.
5. Check your diagnosis against [AUDIT_NOTES.md](./AUDIT_NOTES.md).
