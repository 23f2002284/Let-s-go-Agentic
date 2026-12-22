# Module 06 (`v6`) — Nested Subgraphs, Private Schemas & LIFO Saga Rollback (`Command.PARENT`)

> **LLM Mode:** Offline deterministic (`$0`, real `SqliteSaver` checkpointer inheritance + `subgraphs=True` inspection).

## Why This Upgrade Matters

As workflows grow, dumping every internal field (`wire_ref`, `compensation_stack`, `internal_attempts`) into one giant parent `ClaimState` creates spaghetti.

By extracting payout execution into a **compiled nested subgraph**:
- Internal plumbing stays **private** inside `SettlementState`, while `SettlementInput` / `SettlementOutput` define a crisp contract boundary (and parent `audit_log` is **never** passed in, eliminating `operator.add` double-appending!).
- Compiling with `checkpointer=None` lets the subgraph **inherit** the parent `SqliteSaver` so nested `interrupt()` pauses survive restarts seamlessly.
- If `submit_wire` or `emit_receipt` fails after funds were reserved, `saga_rollback` unwinds `compensation_stack` in **reverse (LIFO) order** (`["void_wire", "release_funds"]`) and jumps straight back to parent node `"manual_reconciliation"` via `Command(goto="manual_reconciliation", graph=Command.PARENT, update=...)`.

## Target Topology

```mermaid
flowchart LR
    START((START)) --> intake_claim
    subgraph settlement["Settlement Subgraph (Private SettlementState, checkpointer=None)"]
        S0((START)) --> reserve_funds --> submit_wire
        submit_wire -- "ok" --> emit_receipt
        submit_wire -. "fail / denied" .-> saga_rollback
        emit_receipt -. "fail" .-> saga_rollback
        saga_rollback --> escalate_parent
    end
    intake_claim --> S0
    emit_receipt -- "Command.PARENT" --> finalize_claim --> END1((END))
    escalate_parent -- "Command.PARENT" --> manual_reconciliation --> END2((END))

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,S0,END1,END2 term
    class intake_claim base
    class reserve_funds,submit_wire,emit_receipt,finalize_claim added
    class saga_rollback,escalate_parent,manual_reconciliation danger
```

## Think First

1. Why does compiling the subgraph with its own `MemorySaver()` break nested interrupts inside a `SqliteSaver`-backed parent?
2. What happens if `escalate_parent` forgets `graph=Command.PARENT`?
3. What happens if `SettlementInput` includes `audit_log` when the parent also defines `audit_log: Annotated[list, operator.add]`?

## Refactor Requirements (`app/`)

- Create `app/settlement.py` with `SettlementInput`, `SettlementOutput`, private `SettlementState`, `reserve_funds`, `submit_wire` (supporting optional nested `interrupt()` when `require_confirm=True`), `emit_receipt`, `saga_rollback` (LIFO), `escalate_parent` (`graph=Command.PARENT`), and `build_settlement_subgraph()` compiled with `checkpointer=None`.
- Keep parent `ClaimState` free of `compensation_stack`, `internal_attempts`, and `wire_ref`.
- Wire `settlement_sub` directly as a node in parent `app/graph.py` with `destinations=("finalize_claim", "manual_reconciliation")`. **Important LangGraph 1.x gotcha:** do *not* add an unconditional edge `settlement -> finalize_claim` alongside `Command.PARENT` escalation — otherwise *both* `finalize_claim` and `manual_reconciliation` fire in the same superstep and collide on `status`! Have both `emit_receipt` (→ `"finalize_claim"`) and `escalate_parent` (→ `"manual_reconciliation"`) exit via `Command(graph=Command.PARENT)`.

## Verification Commands

```powershell
pytest "langgraph-architecture-track/modules/06-subgraphs-and-sagas/test_v6.py" -v
pytest "langgraph-architecture-track/modules/06-subgraphs-and-sagas/pr_audit/test_audit.py" -v
```
