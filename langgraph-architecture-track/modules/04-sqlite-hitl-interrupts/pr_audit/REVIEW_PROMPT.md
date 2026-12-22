# PR Audit 04 — Spot the 3 HITL / Replay Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. These are the **3 most expensive bugs** in real-world production LangGraph systems (double-charging customers and leaking state across users!).

1. Find all **3 bugs** before running tests.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/04-sqlite-hitl-interrupts/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
