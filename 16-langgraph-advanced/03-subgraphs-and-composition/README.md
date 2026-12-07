# Lesson 16-03 · Subgraphs & Composition (Shared vs Private Schemas & `checkpointer=True`)

> **Domain:** Financial Due-Diligence Pipeline · **Concepts:** Shared-Schema Subgraphs, Private-Schema Subgraphs via Adapter Nodes, Subgraph Persistence (`compile(checkpointer=True)`), `get_state(..., subgraphs=True)`

Demonstrates how to compose complex LangGraph workflows out of modular nested `StateGraph`s without leaking internal scratchpads across boundaries:
1. **Shared-Schema Subgraph (`financials_subgraph`):** Shares keys directly with the parent `DueDiligenceState` and mounts cleanly as `parent.add_node("financials", build_financials_subgraph())`.
2. **Private-Schema Subgraph (`legal_risk_subgraph`):** Uses its own isolated `LegalPrivateState` (`raw_clauses`, `internal_scratch_notes`) inside an adapter node (`run_legal_diligence`), keeping noisy intermediate legal text out of the parent state.
3. **Checkpointed Subgraph (`compliance_subgraph.compile(checkpointer=True)`):** Inherits the parent's `MemorySaver` so an `interrupt()` inside the nested subgraph pauses cleanly, can be inspected via `app.get_state(config, subgraphs=True)`, and resumes inside the exact subgraph node via `Command(resume=...)`.

## Files

- `main.py` — Evaluates acquisition target `NovaPay Inc.` across a shared-schema financials subgraph, a private-schema legal risk subgraph (with Gemini structured scoring), and a `checkpointer=True` compliance-gate subgraph that pauses via `interrupt()` and resumes with `Command(resume=...)`.
- `CHALLENGE.md` — Unsolved follow-up challenge for wrapping a stateful multi-turn risk subagent inside a subgraph.

## How to Run

```bash
python 16-langgraph-advanced/03-subgraphs-and-composition/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Compose 3 subgraph patterns inside one parent due-diligence pipeline: shared schema, private isolated schema via adapter, and stateful `checkpointer=True` subgraph supporting mid-subgraph `interrupt()` + `Command(resume=...)`.
2. **What Can Go Wrong:**
   - **Namespace pollution with shared schemas:** Sharing `messages` or `scratch_notes` keys directly with every subgraph causes unrelated subgraphs to overwrite or bloat parent context. Use private schemas + adapter nodes whenever a subgraph has noisy internal reasoning.
   - **Forgetting `checkpointer=True` on stateful subgraphs:** If a subgraph maintains multi-turn memory or pauses on `interrupt()`, compiling it without `checkpointer=True` prevents independent subgraph state inspection/checkpointing across turns.
   - **Calling `get_state(config)` without `subgraphs=True`:** Without `subgraphs=True`, `snapshot.tasks[0].state` won't expose the nested subgraph's internal checkpoint state.
3. **Success Criteria:**
   - `financials` updates parent `revenue_arr_m` and `financial_summary` directly.
   - `legal_diligence` runs `LegalPrivateState` internally without adding `raw_clauses` or `internal_scratch_notes` to parent state keys.
   - `compliance_gate` pauses inside the subgraph (`__interrupt__`), exposes nested subgraph state via `get_state(config, subgraphs=True)`, and resumes cleanly to produce the final investment memo.

## What We Learned (Observed From Live Run)

- **Zero private-schema leakage:** `legal_diligence` ran `LegalPrivateState` (`raw_clauses`, `internal_scratch_notes`) internally via `run_legal_diligence_adapter` and returned only `legal_risk_score=9` and 3 `legal_red_flags` (`Private schema leak check: []`).
- **Nested subgraph checkpoints work natively:** `compliance_subgraph.compile(checkpointer=True)` paused at `next=('evaluate_escalation',)` inside `compliance_gate`, was inspectable via `app.get_state(config, subgraphs=True)`, and resumed cleanly via `Command(resume=...)` without re-running `financials` or `legal_diligence`.
- Multi-turn risk subagent subgraph challenge saved in [CHALLENGE.md](CHALLENGE.md).
