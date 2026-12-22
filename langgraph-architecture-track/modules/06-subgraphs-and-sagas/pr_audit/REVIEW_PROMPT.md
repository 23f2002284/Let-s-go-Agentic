# PR Audit 06 — Spot the 3 Subgraph Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. The AI extracted a nested subgraph — and accidentally introduced **3 classic multi-graph bugs** (`MemorySaver` isolation, missing `Command.PARENT`, and `operator.add` double-appending!).

1. Find all **3 bugs** before running tests.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/06-subgraphs-and-sagas/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
