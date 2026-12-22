# Module 04 (`v4`) — Durable Persistence (`SqliteSaver`), Multi-Approver `interrupt()` & Replay Safety

> **LLM Mode:** Offline deterministic (`$0`, real SQLite disk DB across reconstructed graph instances!).

## Why This Upgrade Matters

Real financial approvals take hours or days. Using `input()` freezes RAM; using `MemorySaver()` loses every pending approval on restart; sharing one `thread_id` leaks Claim A into Claim B.

**And here is the #1 LangGraph rule every engineer must memorize:**
> When you resume a paused node with `Command(resume=...)`, **LangGraph re-executes that node from line 1 up to `interrupt()`**. Any side effect (DB write, email, counter, API payout) placed *before* `interrupt()` will run **twice**!

## Target Topology

```mermaid
flowchart LR
    START((START)) --> intake_claim --> approval_gate["approval_gate\n(ZERO side effects before interrupt)"]
    approval_gate -. "<= $1k auto or approved" .-> execute_payout["execute_payout\n(runs strictly ONCE)"] --> END((END))
    approval_gate -. "rejected at tier 1 or 2" .-> reject_claim --> END
    approval_gate -. "interrupt: manager / finance_vp / compliance" .-> approval_gate
    DB[("SqliteSaver\n(keyed by thread_id)")] <-. "persist & resume" .-> approval_gate

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class intake_claim base
    class approval_gate guard
    class execute_payout added
    class DB store
    class reject_claim danger
```

## Think First

1. Why must `execute_payout` (and any side-effect recorder) live *after* all `interrupt()` calls in a separate downstream node?
2. What happens if you call `app.invoke({"approved": True}, cfg)` instead of `app.invoke(Command(resume={"approved": True}), cfg)`?
3. How do two sequential `interrupt()` calls inside one node behave on the first resume vs. the second resume?

## Refactor Requirements (`app/`)

- `approval_gate(state) -> Command[Literal["execute_payout", "reject_claim"]]`:
  - `amount_usd <= 1_000`: auto-approve (`role="policy_auto"`), goto `execute_payout`.
  - `1_000 < amount_usd <= 10_000`: single `interrupt(...)` for `role="manager"`.
  - `amount_usd > 10_000`: sequential dual `interrupt(...)` — first `finance_vp`, then (only if approved) `compliance_officer`.
  - **Zero side effects before any `interrupt()`.**
- `build_graph(side_effect_recorder=None)` & `build_app(checkpointer=None, side_effect_recorder=None)`.
- `execute_payout` records into `side_effect_recorder` strictly once after approval clears.

## Verification Commands

```powershell
pytest "langgraph-architecture-track/modules/04-sqlite-hitl-interrupts/test_v4.py" -v
pytest "langgraph-architecture-track/modules/04-sqlite-hitl-interrupts/pr_audit/test_audit.py" -v
```
