# Module 03 (`v3`) — Dynamic Fan-Out & Map-Reduce (`Send` + `defer=True`)

> **LLM Mode:** Offline deterministic (`$0`, instant — pure parallel fan-out & superstep barrier mechanics).

## Why This Upgrade Matters

Different claims need different numbers of compliance checks:
- Domestic small claim → `3` checks (`sanctions`, `duplicate_invoice`, `vendor_tier`).
- Cross-border `>= $25k` claim → `5` checks (`+ geo_risk`, `+ board_policy`).
- Explicitly bypassed test/internal claim (`skip_checks=True`) → `0` checks straight to `aggregate_checks`!

Hard-coding 5 edges wastes work; looping synchronously inside one node defeats parallelism and checkpointing. **`Send(node_name, private_payload)`** fans out *N* isolated parallel worker executions in one superstep, and **`defer=True`** guarantees `aggregate_checks` runs **exactly once** after every branch completes!

## Target Topology

```mermaid
flowchart LR
    START((START)) --> intake_claim --> FO{"fan_out_checks\n(dynamic Send)"}
    FO -- "Send x 3 or 5" --> run_check["run_check\n(private CheckWorkerInput)"]
    FO -. "skip_checks (0 tasks)" .-> aggregate_checks
    run_check --> aggregate_checks["aggregate_checks\n(defer=True barrier)"]
    aggregate_checks --> END((END))

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px

    class START,END term
    class intake_claim base
    class FO guard
    class run_check,aggregate_checks added
```

## Think First

1. What happens if `run_check` returns `{"status": "checked"}` (a plain `LastValue` field) when 5 `Send` workers run in the same superstep?
2. What happens if `fan_out_checks` returns `[]` instead of `"aggregate_checks"` when there are 0 checks?
3. Why does `run_check` accept a private `CheckWorkerInput` instead of full `ClaimState`?

## Refactor Requirements (`app/`)

- Add `CheckWorkerInput(TypedDict)` (`check_name`, `invoice_id`, `vendor`, `amount_usd`, `country`) and `check_results: Annotated[list[dict[str, Any]], operator.add]` + `skip_checks: bool`.
- Implement `fan_out_checks(state) -> list[Send] | str`:
  - If `skip_checks`: return `"aggregate_checks"`.
  - Base checks: `sanctions`, `duplicate_invoice`, `vendor_tier`; add `geo_risk` if `country != "US"`; add `board_policy` if `amount_usd >= 25_000`.
- Implement `run_check(worker_input)` returning **only reducer-backed keys** (`check_results`, `flags`, `risk_score`, `audit_log`).
  - Sanctioned vendors: `{"shadow shell llc", "evil corp"}` (`SANCTIONED`, `risk=1.0`, `passed=False`).
  - Duplicate invoices: `{"INV-DUP-1"}` (`DUPLICATE_INVOICE`, `risk=0.90`, `passed=False`).
  - High-risk countries: `{"XX", "ZZ"}` (`HIGH_RISK_GEO`, `risk=0.85`, `passed=False`).
  - Vendor tier `>= $10k`: `TIER_REVIEW`, `risk=0.35`.
  - Board policy `>= $25k`: `BOARD_NOTICE`, `risk=0.50`.
- Register `aggregate_checks` with **`defer=True`**.

## Verification Commands

```powershell
pytest "langgraph-architecture-track/modules/03-send-fanout/test_v3.py" -v
pytest "langgraph-architecture-track/modules/03-send-fanout/pr_audit/test_audit.py" -v
```
