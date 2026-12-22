# Module 00 (`v0`) — Linear `StateGraph`, Schemas & Pregel Supersteps

> **New to this track?** Read [../../START_HERE_BEGINNER_GUIDE.md](../../START_HERE_BEGINNER_GUIDE.md) first.
> **LLM Mode:** Live `gemini-3.8-flash` inside `pytest` (`@pytest.mark.live`).

## Why This Upgrade Matters

Without separate `input_schema`, internal `ClaimState`, and `output_schema`, internal notes and raw incoming emails leak straight back to callers. And without understanding Pregel partial updates, beginners accidentally mutate `state["key"] = value` in place (silently dropped!) or return the whole `state` dict (breaking parallel merges later!).

## Target Topology

```mermaid
flowchart LR
    IN["ClaimInput\n(raw_text only)"] -.-> START((START))
    START --> parse_claim["parse_claim\n(live gemini-3.8-flash)"]
    parse_claim --> draft_decision["draft_decision\n(deterministic)"]
    draft_decision --> END((END)) -.-> OUT["ClaimOutput\n(hides raw_text & draft_notes)"]

    classDef term fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1.5px
    classDef added fill:#065f46,stroke:#34d399,color:#ecfdf5,stroke-width:2.5px
    classDef llm fill:#4c1d95,stroke:#a78bfa,color:#f5f3ff,stroke-width:2.5px
    classDef store fill:#0c4a6e,stroke:#38bdf8,color:#f0f9ff,stroke-width:2px

    class START,END term
    class IN,OUT store
    class parse_claim llm
    class draft_decision added
```

## Think First (Before Editing `app/`)

1. Which fields belong in `ClaimInput`, which belong **only** in internal `ClaimState`, and which belong in `ClaimOutput`?
2. Why should `parse_claim` return a small dictionary of *only* the keys it changed instead of modifying `state` directly?
3. After `draft_decision` runs, what should `app.get_graph().draw_mermaid()` show?

## Refactor Requirements (`app/`)

1. **`app/state.py`:**
   - `ClaimInput`: `raw_text: str`
   - `ClaimOutput`: `invoice_id: str`, `vendor: str`, `amount_usd: float`, `status: str`, `summary: str`
   - `ClaimState`: `raw_text`, `invoice_id`, `vendor`, `amount_usd`, `currency`, `category`, `justification`, `draft_notes`, `status`, `summary`
2. **`app/nodes.py`:**
   - `parse_claim(state)`: call `ChatGoogleGenerativeAI(model=MODEL_NAME).with_structured_output(ParsedClaim)` using `MODEL_NAME = "gemini-3.8-flash"`, and return partial dict (`invoice_id`, `vendor`, `amount_usd`, `currency` uppercased, `category`, `justification`).
   - `draft_decision(state)`: return partial dict with `status="pending_review"`, internal `draft_notes`, and human-readable `summary` mentioning invoice ID, vendor, amount, and category.
3. **`app/graph.py`:**
   - `build_graph()` returns uncompiled `StateGraph(ClaimState, input_schema=ClaimInput, output_schema=ClaimOutput)` with `START -> parse_claim -> draft_decision -> END`.
   - `build_app()` returns `build_graph().compile()`.

## Verification Commands

```powershell
# Run against your live app/ (calls live gemini-3.8-flash):
pytest "langgraph-architecture-track/modules/00-linear-stategraph/test_v0.py" -v

# Check offline topology only:
pytest "langgraph-architecture-track/modules/00-linear-stategraph/test_v0.py" -m "not live" -v

# PR Audit (read pr_audit/REVIEW_PROMPT.md & buggy_graph.py BEFORE running!):
pytest "langgraph-architecture-track/modules/00-linear-stategraph/pr_audit/test_audit.py" -v
```
