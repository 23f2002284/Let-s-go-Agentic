# Module 01 (`v1`) — Custom Reducers & Immutable Audit Ledgers

> **LLM Mode:** Offline deterministic (`$0`, instant — pure state & Pregel merge semantics).

## Why This Upgrade Matters

Without reducers, every node uses **`LastValue`** semantics: if `screen_basic_risk` returns `{"audit_log": [entry2]}`, it **erases** `entry1` written by `intake_claim`. Worse, if a clean local check returns `{"risk_score": 0.10}`, it accidentally **lowers** an earlier high risk score of `0.55`!

Reducers (`Annotated[T, fn]`) define *how* LangGraph combines updates from multiple nodes (and later, parallel `Send` workers!) without losing history.

## Target Topology

```mermaid
flowchart LR
    START((START)) --> intake_claim["intake_claim\n(logs + HIGH_VALUE + risk)"]
    intake_claim --> screen_basic_risk["screen_basic_risk\n(local low risk must NOT lower score!)"]
    screen_basic_risk --> draft_decision["draft_decision\n(final ledger entry + summary)"]
    draft_decision --> END((END))

    subgraph LEDGER["NEW: Reducer-Backed State Channels"]
        R1["audit_log (operator.add)"]
        R2["flags (merge_unique_sorted)"]
        R3["risk_score (max_risk)"]
    end

    intake_claim -. appends .-> R1
    screen_basic_risk -. dedupes .-> R2
    screen_basic_risk -. monotonic .-> R3

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px

    class START,END term
    class draft_decision base
    class intake_claim,screen_basic_risk,R1,R2,R3 added
```

## Think First (Before Editing `app/`)

1. Why must a custom reducer function **never** call `left.append(...)` or `left.extend(...)` in place?
2. What happens if LangGraph invokes your reducer when `left` is `None` or missing on the very first write?
3. Why does `risk_score` need `max_risk` instead of plain `LastValue`?

## Refactor Requirements (`app/`)

1. **`app/state.py`:**
   - Implement pure, associative, `None`-safe reducers:
     - `merge_unique_sorted(left: list[str] | None, right: list[str] | None) -> list[str]`
     - `max_risk(left: float | None, right: float | None) -> float` (clamped `[0.0, 1.0]`)
   - Annotate `ClaimState` with:
     - `audit_log: Annotated[list[dict[str, Any]], operator.add]`
     - `flags: Annotated[list[str], merge_unique_sorted]`
     - `risk_score: Annotated[float, max_risk]`
   - Update `ClaimInput` / `ClaimOutput` for structured offline fields (`invoice_id`, `vendor`, `amount_usd`, `country`, `justification`, `flags`, `risk_score`, `audit_log`, `status`, `summary`).
2. **`app/nodes.py`:**
   - `intake_claim(state)`: tag `HIGH_VALUE` (`risk=0.55`) if `amount_usd >= 10_000`, else `risk=0.15`; append `intake_claim` audit entry.
   - `screen_basic_risk(state)`: tag `CROSS_BORDER` (country != US, risk >= 0.45), `URGENT` ("urgent" in justification, risk >= 0.35), `THIN_JUSTIFICATION` (len < 10, risk >= 0.65); intentionally start `local_risk = 0.10` to prove `max_risk` stays monotonic! Append `screen_basic_risk` audit entry.
   - `draft_decision(state)`: set `status = "manual_review"` if `risk_score >= 0.5` else `"pending_review"`, emit `summary`, append `draft_decision` audit entry.
3. **`app/graph.py`:** Wire `START -> intake_claim -> screen_basic_risk -> draft_decision -> END`.

## Verification Commands

```powershell
pytest "langgraph-architecture-track/modules/01-reducers-and-ledger/test_v1.py" -v
pytest "langgraph-architecture-track/modules/01-reducers-and-ledger/pr_audit/test_audit.py" -v
```
