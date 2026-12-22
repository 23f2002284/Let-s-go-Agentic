# PR Audit 07 — Spot the 3 Production Hardening Bugs Before Running Tests!

Read [buggy_graph.py](./buggy_graph.py) first. This AI-generated graph compiles cleanly — and would **double-pay vendors on timeout, leak data across tenants, and silently skip caching** in production!

1. Find all **3 bugs** (plus the bonus `context_schema` mistake) before running tests.
2. Run:
   ```powershell
   pytest "langgraph-architecture-track/modules/07-production-hardening/pr_audit/test_audit.py" -v
   ```
3. Fix `buggy_graph.py` until green, then check [AUDIT_NOTES.md](./AUDIT_NOTES.md).
