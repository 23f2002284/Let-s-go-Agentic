# Module 05 (`v5`) — Time-Travel Debugging, `update_state` Forking & Checkpoints

> **LLM Mode:** Offline deterministic (`$0`, instant — real `SqliteSaver` checkpoint DAG forensics).

## Why This Upgrade Matters

In production, an upstream model or rule will occasionally mis-score a claim (`risk_score=0.92` instead of `0.25`) and reject a valid vendor. Instead of deleting database rows or paying to re-run every expensive upstream node, LangGraph lets you **fork history immutably**:
- Keep the original bad timeline intact as audit evidence.
- Patch state on the historical snapshot *before* `decide_claim` using `update_state(target.config, patch, as_node="score_claim")`.
- Replay **strictly downstream** with `app.invoke(None, config=forked_cfg)` — upstream `score_claim` call count stays **`1`**!

## Target Topology

```mermaid
flowchart LR
    START((START)) --> score_claim["score_claim\n(call count must stay 1!)"]
    score_claim -. "checkpoint saved here" .-> CP(["Checkpoint\nbefore decide_claim"])
    CP --> decide_bad["decide_claim\n(original: risk 0.92)"] --> reject_claim --> END1((END))
    CP -. "update_state(..., as_node='score_claim')" .-> decide_ok["decide_claim\n(forked: risk 0.25)"] --> execute_payout --> END2((END))

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END1,END2 term
    class score_claim,decide_bad base
    class CP store
    class decide_ok,execute_payout added
    class reject_claim danger
```

## Think First

1. What is the difference between passing `{"configurable": {"thread_id": tid}}` vs `target_snapshot.config` (which includes `checkpoint_id`) to `update_state`?
2. Why does `as_node="score_claim"` matter when patching a checkpoint right before `decide_claim`?
3. What happens if you call `app.invoke(initial_input, forked_cfg)` instead of `app.invoke(None, forked_cfg)`?

## Refactor Requirements (`app/`)

- Add `app/forensics.py` with:
  - `list_history(app, thread_id) -> list`
  - `find_checkpoint_before(app, thread_id, next_node: str)`
  - `fork_and_replay(app, target_snapshot, patch: dict, as_node: str) -> tuple[dict, dict]`
- Wire `score_claim` (accepting injectable `scorer` callback) → `decide_claim` (`Command[Literal["execute_payout", "reject_claim"]]`) → `execute_payout` / `reject_claim`.
- Keep `risk_score: float` as `LastValue` (so forensic `update_state` can lower an erroneous `0.92` to `0.25`) while `audit_log` stays `operator.add` (appending the patch audit entry!).

## Verification Commands

```powershell
pytest "langgraph-architecture-track/modules/05-time-travel-forking/test_v5.py" -v
pytest "langgraph-architecture-track/modules/05-time-travel-forking/pr_audit/test_audit.py" -v
```
