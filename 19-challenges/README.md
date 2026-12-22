# Standalone Boss Challenges (`19-challenges/`)

Eight standalone real-world agent challenges to build from scratch (zero starter boilerplate) after finishing Phases 1–8 in [README.md](../README.md):

1. **Challenge A — Self-Healing Repo Fixer** *(SWE)*: Parse tracebacks, edit code safely inside a sandbox, run `pytest` iteratively until green (max 10 iterations).
2. **Challenge B — Parallel Multi-Pass PR Reviewer** *(SWE / Security)*: Fan out across files (`Send(...)`) for naming/style, bugs, and security checks; merge into a typed Pydantic review.
3. **Challenge C — On-Call SRE Incident Detective** *(SRE)*: Hybrid RAG runbook lookup + SQL/log tool calls + model fallback + structured root-cause escalation.
4. **Challenge D — Crash-Proof Order & Payment Reconciler** *(FinOps)*: Durable `SqliteSaver`, `interrupt()` above threshold, deterministic `idempotency_key`, reverse Saga rollback.
5. **Challenge E — The 200KB Context-Bomb Survival Test** *(Data / SQL)*: Process oversized dumps via offloading / DeepAgents VFS eviction / `RLM` REPL without blowing context limits.
6. **Challenge F — Automated Red-Team Security Harness** *(Security)*: Launch prompt injection, delimiter escape, Unicode smuggling, and path traversal attacks against your own agents.
7. **Challenge G — Adaptive System-Design Interviewer** *(Coaching)*: Multi-turn technical interviewer backed by `BaseStore` learner profiles + scored rubric feedback.
8. **Challenge H — Visual UI Bug Hunter** *(Browser / Vision)*: Playwright DOM + screenshot inspection loop flagging visual spec mismatches.
