# PR Audit 03 — Spot the 3 Fan-Out (`Send`) Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. The AI tried to parallelize compliance checks — and introduced 3 classic concurrency/fan-out bugs.

1. Identify all **3 bugs** before running tests.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/03-send-fanout/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
