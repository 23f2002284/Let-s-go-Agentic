# Module 02 (`v2`) — Conditional Routing, Bounded Critique Cycles & `Command`

> **LLM Mode:** Hybrid — offline policy-branch assertions + **Live `gemini-3.8-flash`** (`@pytest.mark.live`) compliance writer ↔ critic loop!

## Why This Upgrade Matters

Real workflows are not straight lines:
- Tiny low-risk claims should skip expensive LLM calls (`fast_track`).
- Sanctioned/extreme-risk claims should bounce immediately (`escalate_reject`).
- Borderline high-value claims need a **writer ↔ critic self-correction loop** — **strictly bounded** by `revision_count >= max_revisions` so two LLMs never argue forever burning API money!

This module also contrasts **`add_conditional_edges`** (routing separate from state update) with **`Command(goto=..., update=...)`** (atomic state update + jump, requiring `Literal[...]` / `destinations=` so `draw_mermaid()` stays truthful!).

## Target Topology

```mermaid
flowchart LR
    START((START)) --> intake_claim
    intake_claim --> G{"route_after_policy\n(pure router)"}
    G -- "low risk & <= $1k" --> fast_track --> END((END))
    G -- "sanctioned / risk >= 0.9" --> escalate_reject --> END
    G -- "borderline" --> draft_justification["draft_justification\n(gemini-3.8-flash)"]
    draft_justification --> critique_justification["critique_justification\n(gemini-3.8-flash + Command)"]
    critique_justification -. "Command: revise & < max" .-> draft_justification
    critique_justification -. "Command: approved or >= max" .-> ready_for_approval --> END

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef base fill:#1e293b,stroke:#64748b,color:#e2e8f0,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef guard fill:#78350f,stroke:#fbbf24,color:#fffbeb,stroke-width:2px
    classDef danger fill:#7f1d1d,stroke:#f87171,color:#fef2f2,stroke-width:2px

    class START,END term
    class intake_claim base
    class G guard
    class fast_track,ready_for_approval added
    class escalate_reject danger
    class draft_justification,critique_justification llm
```

## Think First

1. Why must `route_after_policy` be a **pure** function (zero DB writes, zero LLM calls)?
2. What happens to `app.get_graph().draw_mermaid()` if `critique_justification` returns untyped `Command` instead of `Command[Literal["draft_justification", "ready_for_approval"]]`?
3. What happens if the critic LLM keeps returning `approved=False` and you forgot the `revision_count >= max_revisions` guard?

## Refactor Requirements (`app/`)

- Add `MemoCritique` Pydantic schema (`approved: bool`, `feedback: str`) and `extract_text()` in `app/schemas.py` (`MODEL_NAME = "gemini-3.8-flash"`).
- Add `compliance_memo`, `critic_feedback`, `revision_count`, `max_revisions` to `ClaimState`.
- Add pure `route_after_policy(state) -> Literal["fast_track", "draft_justification", "escalate_reject"]` wired via `add_conditional_edges`.
- Add `fast_track`, `escalate_reject`, `draft_justification` (live `gemini-3.8-flash`), `critique_justification` (live `gemini-3.8-flash` returning `Command[Literal["draft_justification", "ready_for_approval"]]`), and `ready_for_approval`.

## Verification Commands

```powershell
# Offline policy routes + Mermaid check:
pytest "langgraph-architecture-track/modules/02-routing-cycles-command/test_v2.py" -m "not live" -v

# Full suite including live gemini-3.8-flash critique loop:
pytest "langgraph-architecture-track/modules/02-routing-cycles-command/test_v2.py" -v

# PR Audit:
pytest "langgraph-architecture-track/modules/02-routing-cycles-command/pr_audit/test_audit.py" -v
```
