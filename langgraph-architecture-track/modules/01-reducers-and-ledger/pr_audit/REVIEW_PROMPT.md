# PR Audit 01 — Spot the 3 Reducer Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. Every function looks simple and compiles cleanly — yet audit entries vanish, flags duplicate, and caller state gets silently mutated!

1. List the **3 reducer bugs** before running `pytest`.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/01-reducers-and-ledger/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
