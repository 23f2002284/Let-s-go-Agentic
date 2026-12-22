# PR Audit 02 — Spot the 3 Routing & Cycle Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. The AI assistant claimed it built a "clean self-correcting review loop."

1. Find the **3 bugs** (one causes an infinite crash, one blinds your diagram, one breaks routing & purity).
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/02-routing-cycles-command/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
