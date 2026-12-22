# PR Audit 05 — Spot the 3 Time-Travel Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. The AI's `rewind_and_fix` function looks completely plausible — yet it mutates the wrong checkpoint, picks the wrong branch, and re-runs the expensive upstream step!

1. Find all **3 bugs** before running tests.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/05-time-travel-forking/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
