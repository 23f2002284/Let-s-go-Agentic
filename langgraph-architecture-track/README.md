# ClaimFlow Desk — LangGraph Architecture Track (`v0` → `v7`)

> **New to LangGraph?** Read **[START_HERE_BEGINNER_GUIDE.md](./START_HERE_BEGINNER_GUIDE.md)** first — it explains what we're building, every core concept in plain English, and *why* each upgrade matters before you touch any code.

A focused, **single-evolving-project** mastery track. Instead of reading isolated demo scripts, you continuously refactor **one real codebase (`app/`)** — **ClaimFlow Desk**, a Multi-Stage Financial Claims Disbursement & Compliance Desk — from a 2-node intake graph (`v0`) all the way to a hardened multi-tenant production workflow (`v7`).

Every module pairs **two** skills:
1. **Build-by-Refactoring (`app/` + `test_vN.py`)** — architect each upgrade yourself against a strict `pytest` contract.
2. **Verify AI-Generated Code (`pr_audit/`)** — inspect realistic buggy LangGraph code, diagnose subtle flaws *before* running `test_audit.py`, patch them green, and read `AUDIT_NOTES.md`.

---

## Evolution Map (`v0` → `v7`)

```mermaid
flowchart LR
    V0["v0 · Linear Graph\nSchemas + Live Gemini"]
    V1["v1 · Reducers\nImmutable Audit Ledger"]
    V2["v2 · Cycles & Command\nCritique Loop + Live Gemini"]
    V3["v3 · Send Fan-Out\nParallel Checks + defer=True"]
    V4["v4 · SqliteSaver\nMulti-Approver interrupt()"]
    V5["v5 · Time Travel\nHistory + update_state Fork"]
    V6["v6 · Subgraphs\nPrivate Schema + Saga"]
    V7["v7 · Production\nRuntime + BaseStore + Policies"]

    V0 --> V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7

    classDef stage fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:1.8px
    class V0,V1,V2,V3,V4,V5,V6,V7 stage
```

---

## Visual Architecture Evolution (`v0` → `v7`)

Every module below highlights **what is brand new** on top of the previous version so you can watch **ClaimFlow Desk** grow from a 2-node intake line into a full production architecture.

```mermaid
flowchart LR
    L1["Carried Over\n(Previous Version)"]
    L2["NEW Concept\nAdded This Module"]
    L3["Live LLM\n(gemini-3.8-flash)"]
    L4["Control / Safety\n(HITL / Guard / Router)"]
    L5["Persistence / Memory\n(SQLite / Store / Cache / Runtime)"]
    L6["Reject / Rollback\n(Failure Path)"]

    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class L1 base
    class L2 added
    class L3 llm
    class L4 guard
    class L5 store
    class L6 danger
```

### `v0` · Linear `StateGraph` & Schema Boundaries
*From a messy email in → to a clean receipt out (hiding `raw_text` & `draft_notes`).*

```mermaid
flowchart LR
    IN["ClaimInput\n(raw_text only)"]
    START((START))
    P["parse_claim\n(gemini-3.8-flash\nstructured output)"]
    D["draft_decision\n(status + summary)"]
    END((END))
    OUT["ClaimOutput\n(hides raw_text\n& draft_notes)"]

    IN -.-> START --> P --> D --> END -.-> OUT

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px

    class START,END term
    class IN,OUT store
    class P llm
    class D added
```

### `v1` · Custom Reducers & Immutable Audit Ledger
*Nodes stop overwriting each other — every step merges safely into a shared ledger.*

```mermaid
flowchart LR
    START((START))
    I["intake_claim\n(tags HIGH_VALUE)"]
    S["screen_basic_risk\n(low local score)"]
    D["draft_decision\n(final summary)"]
    END((END))

    subgraph LEDGER["NEW: Reducer-Backed State Channels"]
        direction TB
        R1["audit_log\n(operator.add)"]
        R2["flags\n(merge_unique_sorted)"]
        R3["risk_score\n(max_risk monotonic)"]
    end

    START --> I --> S --> D --> END
    I -. appends .-> R1
    S -. dedupes .-> R2
    S -. never lowers .-> R3
    D -. appends .-> R1

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px

    class START,END term
    class D base
    class I,S,R1,R2,R3 added
```

### `v2` · Conditional Routing, Bounded Critique Cycles & `Command`
*Cheap claims skip the LLM; sketchy ones reject immediately; borderline claims loop safely.*

```mermaid
flowchart LR
    START((START))
    I["intake_claim"]
    G{"route_after_policy\n(pure router)"}
    F["fast_track\n(<= $1k, skips LLM)"]
    RJ["escalate_reject\n(sanctioned / risk >= 0.9)"]
    W["draft_justification\n(gemini-3.8-flash)"]
    C["critique_justification\n(gemini-3.8-flash\nCommand + Literal)"]
    RD["ready_for_approval"]
    END((END))

    START --> I --> G
    G -- "low risk & <= $1k" --> F --> END
    G -- "sanctioned / high risk" --> RJ --> END
    G -- "borderline" --> W --> C
    C -. "revise & rev < max" .-> W
    C -. "approved or rev >= max" .-> RD --> END

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class I base
    class G guard
    class F,RD added
    class RJ danger
    class W,C llm
```

### `v3` · Dynamic Parallel Fan-Out (`Send`) & `defer=True` Reduce
*3, 5, or 0 isolated compliance workers run in parallel and merge exactly once.*

```mermaid
flowchart LR
    START((START))
    I["intake_claim"]
    FO{"fan_out_checks\n(dynamic Send)"}

    subgraph WORKERS["Parallel Superstep (Private CheckWorkerInput)"]
        direction TB
        W1["run_check: sanctions"]
        W2["run_check: duplicate_invoice"]
        W3["run_check: vendor_tier"]
        W4["run_check: geo_risk\n(if non-US)"]
        W5["run_check: board_policy\n(if >= $25k)"]
    end

    AGG["aggregate_checks\n(defer=True barrier)"]
    END((END))

    START --> I --> FO
    FO -- "Send" --> W1
    FO -- "Send" --> W2
    FO -- "Send" --> W3
    FO -. "optional" .-> W4
    FO -. "optional" .-> W5
    FO -. "skip_checks (0 tasks)" .-> AGG
    W1 --> AGG
    W2 --> AGG
    W3 --> AGG
    W4 --> AGG
    W5 --> AGG
    AGG --> END

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px

    class START,END term
    class I base
    class FO guard
    class W1,W2,W3,W4,W5,AGG added
```

### `v4` · Durable Persistence (`SqliteSaver`) & Multi-Approver `interrupt()`
*Pauses survive server restarts; side effects live strictly AFTER approval clears.*

```mermaid
flowchart LR
    START((START))
    I["intake_claim"]
    A["approval_gate\n(ZERO side effects\nbefore interrupt!)"]
    H1["interrupt #1\nmanager or finance_vp"]
    H2["interrupt #2\ncompliance_officer\n(if > $10k)"]
    PAY["execute_payout\n(runs strictly ONCE)"]
    REJ["reject_claim"]
    DB[("SqliteSaver\n(keyed by thread_id)")]
    END((END))

    START --> I --> A
    A -. "<= $1k auto" .-> PAY --> END
    A -. "$1k-$10k / >$10k" .-> H1
    H1 -. "Command(resume=...)" .-> H2
    H1 -. "rejected" .-> REJ --> END
    H2 -. "approved" .-> PAY
    H2 -. "rejected" .-> REJ
    A <-. "checkpoint & resume" .-> DB

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class I base
    class A,H1,H2 guard
    class PAY added
    class DB store
    class REJ danger
```

### `v5` · Time-Travel Debugging & Immutable Timeline Forking
*Fix a bad upstream score without erasing audit evidence or re-running upstream work.*

```mermaid
flowchart LR
    START((START))
    SC["score_claim\n(call count stays 1!)"]
    CP1(["Saved Checkpoint\nbefore decide_claim"])
    DC_BAD["decide_claim\n(original: risk 0.92)"]
    REJ["reject_claim\n(original timeline kept)"]
    PATCH["update_state\n(target.config, risk=0.25,\nas_node='score_claim')"]
    DC_OK["decide_claim\n(invoke(None, forked_cfg))"]
    PAY["execute_payout\n(forked timeline)"]
    END1((END))
    END2((END))

    START --> SC --> CP1
    CP1 --> DC_BAD --> REJ --> END1
    CP1 -. "rewind & fork" .-> PATCH --> DC_OK --> PAY --> END2

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END1,END2 term
    class SC,DC_BAD base
    class CP1,PATCH store
    class DC_OK,PAY added
    class REJ danger
```

### `v6` · Nested Subgraphs, Private Schemas & LIFO Saga Rollback
*Settlement runs in its own isolated room, inherits the parent checkpointer, rolls back LIFO on failure, and exits via `Command.PARENT`.*

```mermaid
flowchart LR
    START((START))
    I["intake_claim\n(parent ClaimState)"]

    subgraph SUB["NEW: settlement Subgraph (Private SettlementState, checkpointer=None)"]
        direction LR
        S0((START)) --> R["reserve_funds\n(+release_funds)"]
        R --> W["submit_wire\n(optional interrupt\n+void_wire)"]
        W -- "ok" --> E["emit_receipt"]
        W -. "fail / denied" .-> SB["saga_rollback\n(LIFO unwind)"]
        E -. "fail" .-> SB
        SB --> EP["escalate_parent"]
    end

    FIN["finalize_claim\n(paid)"]
    MAN["manual_reconciliation\n(SETTLEMENT_ROLLED_BACK)"]
    END1((END))
    END2((END))

    START --> I --> S0
    E -- "Command.PARENT" --> FIN --> END1
    EP -- "Command.PARENT" --> MAN --> END2

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,S0,END1,END2 term
    class I base
    class R,W,E,FIN added
    class SB,EP,MAN danger
```

### `v7` · Production Hardening (`Runtime`, `BaseStore`, Policies & Live Memo)
*Tenant isolation, safe retries, cached lookups, duplicate-payout prevention, step budgets & executive memo synthesis.*

```mermaid
flowchart LR
    CTX(["DeskContext via Runtime\n(clients + tenant limits\nOUTSIDE ClaimState)"])
    STORE[("BaseStore\n(tenant_id, 'vendors')")]
    CACHE[("InMemoryCache\n(TTL 60s)")]

    START((START))
    SL["sanctions_lookup\n(RetryPolicy x3)"]
    PL["policy_table_lookup\n(CachePolicy 60s)"]
    VM["vendor_memory_check\n(cross-thread history)"]
    BG{"budget_guard\n(RemainingSteps)"}
    DR{"decision_router"}
    PAY["execute_payout\n(idempotency_key,\nNO blind retry!)"]
    REJ["record_vendor_rejection\n(updates tenant Store)"]
    MEMO["synthesize_memo\n(gemini-3.8-flash)"]
    END((END))

    START --> SL --> PL --> VM --> BG
    BG -. "loop > 4 steps" .-> BG
    BG -. "low steps" .-> MEMO
    BG -- "ready" --> DR
    DR -- "approved" --> PAY --> MEMO
    DR -- "flagged / fraud" --> REJ --> MEMO
    MEMO --> END

    CTX -. "DI per call" .-> SL
    CTX -. "DI per call" .-> PAY
    CACHE <-. "cache hit/miss" .-> PL
    STORE <-. "tenant-isolated" .-> VM
    REJ -. "write fraud count" .-> STORE

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class CTX,STORE,CACHE store
    class SL,PL,VM,PAY added
    class BG,DR guard
    class REJ danger
    class MEMO llm
```

### Full Picture — Unified ClaimFlow Desk Blueprint (`v0` + `v1` + `v2` + `v3` + `v4` + `v5` + `v6` + `v7`)
*How every pattern you master across all 8 modules snaps together into one real-world system.*

```mermaid
flowchart TD
    IN["Caller Request (ClaimInput)"] --> INTAKE["v0: parse_claim (gemini-3.8-flash)\nv1: Reducers (audit_log, flags, max_risk)"]
    INTAKE --> LOOKUPS["v7: sanctions_lookup (RetryPolicy)\n+ policy_table_lookup (CachePolicy)\n+ vendor_memory_check (tenant BaseStore)"]
    LOOKUPS --> FANOUT["v3: Dynamic Send Fan-Out\n(sanctions, duplicate, tier, geo, board)\n-> aggregate_checks (defer=True)"]
    FANOUT --> ROUTE{"v2: Policy Router"}
    ROUTE -- "sanctioned / extreme" --> REJECT["Reject + v7: Update Tenant BaseStore"]
    ROUTE -- "low risk <= $1k" --> SETTLE
    ROUTE -- "borderline" --> LOOP["v2: Writer <-> Critic Loop (gemini-3.8-flash)\nCommand + Literal + max_revisions\n+ v7: RemainingSteps guard"]
    LOOP --> HITL["v4: Durable Approval Gate\n(SqliteSaver + thread_id)\nDual interrupt() > $10k\n(ZERO side effects before pause!)"]
    HITL -. "v5: Forensic Time-Travel Fork\nupdate_state(..., as_node=...) -> invoke(None)" .-> HITL
    HITL -- "rejected" --> REJECT
    HITL -- "approved" --> SETTLE

    subgraph SETTLE["v6: Isolated Settlement Subgraph (Private Schema, checkpointer=None)"]
        RES["reserve_funds"] --> WIRE["submit_wire (v7: idempotency_key)"] --> RCPT["emit_receipt"]
        WIRE -. "failure" .-> SAGA["LIFO saga_rollback -> Command.PARENT"]
        RCPT -. "failure" .-> SAGA
    end

    SETTLE -- "ok" --> MEMO["v7: synthesize_memo (gemini-3.8-flash)"]
    SAGA --> RECON["manual_reconciliation"] --> MEMO
    REJECT --> MEMO
    MEMO --> OUT["Clean Public Receipt (ClaimOutput)"]

    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class IN,OUT store
    class INTAKE,LOOP,MEMO llm
    class LOOKUPS,FANOUT,RES,WIRE,RCPT added
    class ROUTE,HITL guard
    class REJECT,SAGA,RECON danger
```

---

## Folder Layout

- `START_HERE_BEGINNER_GUIDE.md` — Beginner-friendly explanation of the whole project, analogies & significance.
- `app/` — **Your live evolving codebase.** Starts at the unsolved `v0` starter skeleton.
- `modules/00-.../` → `modules/07-.../` — Each module's `SPEC.md`, `test_vN.py`, and `pr_audit/` (`REVIEW_PROMPT.md`, `buggy_graph.py`, `test_audit.py`, `AUDIT_NOTES.md`).
- `solutions/v0/` → `solutions/v7/` — Clean, verified reference snapshots (peek *after* attempting, or diff once green).
- `REVIEW_CHECKLIST.md` — Reusable 8-step blank-sheet design blueprint + AI-generated code audit checklist.
- `FINAL_EXAM.md` + `exam/` — Unseen blank-sheet design prompt + 6-bug multi-layer PR audit capstone (no hints).
- `conftest.py` & `pytest.ini` — Loads root `.env` and binds package `claimflow` to `$CLAIMFLOW_TARGET` (default: `app`).

---

## Progress Checklist (`v0` → `v7`)

| Done | Version | Module | Focus | `pytest` Mode |
| :---: | :---: | :--- | :--- | :--- |
| `[ ]` | `v0` | [00-linear-stategraph](modules/00-linear-stategraph/SPEC.md) | `StateGraph`, `input_schema`/`output_schema`, partial updates, Mermaid | Live `gemini-3.8-flash` (`@pytest.mark.live`) |
| `[ ]` | `v1` | [01-reducers-and-ledger](modules/01-reducers-and-ledger/SPEC.md) | `Annotated` reducers, `audit_log`, unique flags, monotonic `risk_score` | Offline deterministic |
| `[ ]` | `v2` | [02-routing-cycles-command](modules/02-routing-cycles-command/SPEC.md) | Conditional edges, `Command(goto=..., update=...)`, `Literal`, bounded critique cycle | Hybrid + Live `gemini-3.8-flash` |
| `[ ]` | `v3` | [03-send-fanout](modules/03-send-fanout/SPEC.md) | Dynamic `Send(...)` parallel workers, private worker payload, `defer=True` aggregator | Offline deterministic |
| `[ ]` | `v4` | [04-sqlite-hitl-interrupts](modules/04-sqlite-hitl-interrupts/SPEC.md) | `SqliteSaver`, `thread_id` isolation, tiered/dual `interrupt()`, replay safety | Offline deterministic |
| `[ ]` | `v5` | [05-time-travel-forking](modules/05-time-travel-forking/SPEC.md) | `get_state_history`, `update_state(..., as_node=...)`, immutable timeline forking | Offline deterministic |
| `[ ]` | `v6` | [06-subgraphs-and-sagas](modules/06-subgraphs-and-sagas/SPEC.md) | Nested subgraph private schema, LIFO Saga rollback, `Command.PARENT`, checkpointer inheritance | Offline deterministic |
| `[ ]` | `v7` | [07-production-hardening](modules/07-production-hardening/SPEC.md) | `Runtime`/`context_schema`, tenant `BaseStore`, `RetryPolicy`, `CachePolicy`, `idempotency_key`, `RemainingSteps` | Hybrid + Live `gemini-3.8-flash` |
| `[ ]` | Final | [FINAL_EXAM.md](FINAL_EXAM.md) | Unseen blank-sheet architecture design + 6-bug capstone PR audit | Offline deterministic |

---

## Essential Commands (Windows PowerShell)

Run from the repository root (`c:\Users\praty\Desktop\30 Days\agentic concepts`):

```powershell
# 1) Test your live evolving code in app/ (example: Module 00)
Remove-Item Env:CLAIMFLOW_TARGET -ErrorAction SilentlyContinue
pytest "langgraph-architecture-track/modules/00-linear-stategraph/test_v0.py" -v

# 2) Skip live Gemini calls when you only want fast offline checks
pytest "langgraph-architecture-track/modules/02-routing-cycles-command/test_v2.py" -m "not live" -v

# 3) Run a module's PR Audit checkpoint (fails initially until you fix buggy_graph.py!)
pytest "langgraph-architecture-track/modules/01-reducers-and-ledger/pr_audit/test_audit.py" -v

# 4) Verify a reference snapshot without modifying app/
$env:CLAIMFLOW_TARGET = "solutions/v3"
pytest "langgraph-architecture-track/modules/03-send-fanout/test_v3.py" -v
Remove-Item Env:CLAIMFLOW_TARGET -ErrorAction SilentlyContinue
```

> **Note on evolving `app/`:** Each `test_vN.py` tests the contract of milestone `vN`. Once you advance `app/` past an intentionally breaking schema upgrade (e.g., adding `DeskContext` / `Runtime` in `v7`), older snapshots remain 100% runnable via `$env:CLAIMFLOW_TARGET = "solutions/vN"`.
