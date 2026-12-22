# Cumulative Intermediate Gate Projects (`20-mini-projects/`)

> **Why Gate Projects Between Phases?**  
> Each lesson checks one concept in isolation. These **6 Cumulative Gate Projects (`GP-1`–`GP-6`)** sit **between major curriculum milestones** so you integrate *every prior skill learned up to that checkpoint* before advancing.

---

## How Each Gate Works (Red-to-Green, Zero Spoilers)

Each `gpX-.../` folder contains:
1. **`README.md`** — Architecture diagram + Concept-to-Function traceability table.
2. **`fixtures/`** — Deterministic local SQLite/DuckDB/runbook/workspace test fixtures.
3. **`app.py`** — Clean typed contracts (`Pydantic` / `dataclass` / `TypedDict`) with **`TODO` / `NotImplementedError` starter stubs** (no solution spoilers).
4. **`test_project.py`** — Automated grading suite where **`test_00` passes immediately** (proving fixtures work cleanly) and **`test_01+` fail on `NotImplementedError`** until you build `app.py` to turn every check green!

---

## Checkpoint Schedule Across the Curriculum

| Gate | Folder | Complete After | Domain | Cumulative Concepts Integrated | Red Baseline |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GP-1** | [gp1-finops-control-plane](./gp1-finops-control-plane/README.md) | `04-04` *(Part 1)* | FinOps Control | `@tool`, Bounded ReAct, Pinned Window, Router, Plan+Reflect, Orchestrator/Handoffs, `SqliteSaver` `interrupt()`, Idempotency & Sagas (`01`–`04`) | `1 passed, 6 failed` |
| **GP-2** | [gp2-hybrid-runbook-and-eval-gate](./gp2-hybrid-runbook-and-eval-gate/README.md) | `08-03` *(Part 2a)* | SRE / Eval | `GP-1` + BM25+RRF RAG (`05`), Trajectory Verifier, `pass^k`, Mutant Audit, `macro_mcc`, `Hodoscope` (`06`), Async Streaming (`07`), JSONL Trace Logs (`08`) | `1 passed, 5 failed` |
| **GP-3** | [gp3-hardened-mcp-coding-workbench](./gp3-hardened-mcp-coding-workbench/README.md) | `14-02` *(Part 2b)* | SWE / Security | `GP-1..2` + Simplified Unified Diffs, Orphaned `tool_call_id`, `CodeAct` + `MCP_API_KEY` Broker (`09`, `13`), `AI Control` & Quarantine (`10`), `Mem0` CRUD + `SkillWeaver` + `TroVE` (`12`), Router + Semantic Cache (`14`) | `1 passed, 5 failed` |
| **GP-4** | [gp4-durable-multi-tenant-mesh](./gp4-durable-multi-tenant-mesh/README.md) | `Phase 7` (`16-05` & `16-06`) | Logistics / SWE | `GP-1..3` + LangChain v1 Middleware & `ToolRuntime` (`15`), `Send(...)` Map-Reduce, Nested Subgraph `Command.PARENT`, `@entrypoint`/`@task` Crash Replay & `RemainingSteps` (`16`) | `1 passed, 5 failed` |
| **GP-5** | [gp5-deepagents-qa-sse-studio](./gp5-deepagents-qa-sse-studio/README.md) | `18-03` *(Part 3b)* | Vision / Serving | `GP-1..4` + `CompositeBackend` VFS, `24KB` DOM Eviction, `SKILL.md` Frontmatter (`17`), UI Spec Defect Checks & FastAPI SSE + `POST /resume` (`18`) | `1 passed, 4 failed` |
| **GP-6** | [gp6-frontier-rlm-and-rl-improver](./gp6-frontier-rlm-and-rl-improver/README.md) | `23-01` *(Frontier)* | Search / Agent RL | Full `01`–`18` + `RLM` REPL over 160KB Logs, `MBR-Exec` DuckDB SQL, `PDR` Voting, `WebDreamer` Guard (`22`), `m_t` Mask, `SeqExt`, `TITO`, PyTorch `Dr. GRPO + DAPO` + Async Clip (`23`) | `1 passed, 5 failed` |

---

## Verify Any Gate (Or All 6 Fixture Sanity Checks)
```powershell
# Run an individual gate while solving it:
pytest "20-mini-projects/gp1-finops-control-plane/test_project.py" -v

# Check fixture sanity (`test_00`) across all 6 gates at once:
pytest --import-mode=importlib 20-mini-projects/gp*/test_project.py -k "test_00" -v
```
