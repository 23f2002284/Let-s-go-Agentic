# Audit Notes 00 — Root Causes & How to Spot Them

1. **In-place mutation dropped silently (`draft_decision`)**
   - *Bug:* `state["status"] = "pending_review"` followed by `return {}`.
   - *Why it fails:* LangGraph only commits keys present in the **returned dictionary**. Returning `{}` tells Pregel "nothing changed", so `status` stayed `"parsed"` and `summary` remained missing.
   - *Why AI generates it:* LLMs trained on imperative Python treat `state` like a mutable dict passed by reference.

2. **Returning full copied `state` instead of partial delta (`parse_claim_stub`)**
   - *Bug:* `updated = dict(state); ...; return updated`.
   - *Why it fails:* In future parallel supersteps, returning untouched keys like `raw_text` or `flags` triggers `InvalidUpdateError` conflicts or re-applies reducers twice!
   - *Rule:* Always return **only** the keys this node intentionally produced or updated.

3. **Wrong `output_schema` + dangling orphan node**
   - *Bug:* `ClaimOutput` exposed internal `raw_text` and omitted `summary`, while `audit_orphan` was registered with `add_node` but never wired to any edge.
   - *How to catch fast:* Always inspect `list(out.keys())` and print `app.get_graph().draw_mermaid()` right after compiling.
