# Lesson 16-02 · `Command(goto=..., update=...)` & `Command(graph=Command.PARENT)`

> **Domain:** Supply-Chain Logistics Swarm · **Concepts:** `Command` Combined State + Routing, Return Type Edge Annotations (`Command[Literal[...]]`), Subgraph-to-Parent Jumps (`Command.PARENT`)

Demonstrates LangGraph's `Command` primitive for agent hand-offs and hierarchical escalation without boilerplate `add_conditional_edges(...)` routers:
1. **Atomic State Update + Routing:** Nodes return `Command(goto="next_node", update={...})`, combining state mutation and transition logic in one place.
2. **Subgraph-to-Parent Handoff (`Command.PARENT`):** A nested `customs_clearance` subgraph inspects cargo compliance and either routes back to parent `finalize_dispatch` or jumps straight to parent `escalate_ops` when export-controlled goods are flagged.

## Files

- `main.py` — Runs a Supply-Chain Logistics swarm (`inventory_agent` → `carrier_agent` → `customs_clearance` subgraph → `finalize_dispatch` / `escalate_ops`) across a clean EU server shipment and an export-controlled cargo escalation.
- `CHALLENGE.md` — Unsolved follow-up challenge for bidirectional `Inventory ↔ Carrier ↔ Customs` hand-offs with hop-limit protection.

## How to Run

```bash
python 16-langgraph-advanced/02-command-routing-and-handoffs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Route shipments across Inventory, Carrier, and nested Customs nodes using `Command(goto=..., update=...)`, and escalate blocked shipments from inside the Customs subgraph directly to the parent graph via `Command(graph=Command.PARENT, ...)`.
2. **What Can Go Wrong:**
   - **Missing `Command[Literal[...]]` return annotation:** Without declaring possible `goto` targets in the node's return type hint, LangGraph cannot statically validate or visualize downstream targets (unless listed in `ends=` / `add_conditional_edges`).
   - **Forgetting `graph=Command.PARENT` inside a subgraph:** Returning `Command(goto="escalate_ops")` without `graph=Command.PARENT` looks for `"escalate_ops"` inside the *subgraph* and crashes with an unknown node error.
   - **Shared reducer expectations on `Command.PARENT`:** When a subgraph returns `Command(graph=Command.PARENT, update={"audit_trail": [...]})`, parent reducers (`operator.add`) merge the subgraph update cleanly into parent state.
3. **Success Criteria:**
   - Scenario 1 flows `inventory_agent -> carrier_agent -> customs_clearance (subgraph) -> finalize_dispatch`, ending with `status="dispatched"`.
   - Scenario 2 triggers `Command(graph=Command.PARENT, goto="escalate_ops")` inside the `customs_clearance` subgraph, landing cleanly in `escalate_ops` with `status="escalated_to_trade_compliance"`.

## What We Learned (Observed From Live Run)

- **Don't mix static `add_edge` with `Command(graph=Command.PARENT)`:** Adding a static `graph.add_edge("customs_clearance", "finalize_dispatch")` caused `finalize_dispatch` to run *alongside* `escalate_ops` when `Command.PARENT` jumped to `escalate_ops` (triggering `InvalidUpdateError` on `status`). Having both subgraph exits jump via `Command(graph=Command.PARENT, ...)` plus `destinations=(...)` kept routing mutually exclusive.
- **Forward needed subgraph state inside `Command.PARENT.update`:** Jumping straight to the parent bypasses normal subgraph-exit state merging, so `issue_customs_release` explicitly passes `"customs_status"` and its `audit_trail` delta upward.
- Bidirectional hand-off + hop-limit challenge saved in [CHALLENGE.md](CHALLENGE.md).
