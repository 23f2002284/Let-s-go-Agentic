# Challenge 16-03 · Stateful Subgraph Wrapping a Multi-Turn Risk Subagent

> **Domain:** Financial Due-Diligence Pipeline · **Builds on:** [main.py](main.py)

## Why This Matters

In real M&A or underwriting systems, a sub-team agent (e.g., *Cybersecurity & Compliance Risk Subagent*) holds its own **multi-turn conversation memory** across multiple parent invocations on the same `thread_id`, so when the parent asks a follow-up question in Turn 2, the subagent remembers what it checked in Turn 1 without dumping its full tool transcript into the parent graph!

## Your Mission

1. **Build a Multi-Turn Private Subgraph (`compile(checkpointer=True)`):**
   - Give `risk_subagent_graph` a private `RiskSubagentState(messages: Annotated[list, add_messages], checked_controls: list[str], risk_rating: str)`.
   - Wrap a `create_agent` or 2-node tool loop (`check_soc2_status`, `check_pci_audit`) inside it and compile with `checkpointer=True`.
2. **Prove Persistent Subgraph Memory Across Parent Turns:**
   - **Parent Turn 1 (`thread_id="deal-42"`):** Ask `"Check NovaPay's SOC2 status"` -> subgraph records `"SOC2"` in `checked_controls` and keeps its private `messages` checkpointed.
   - **Parent Turn 2 (same `thread_id="deal-42"`):** Ask `"Now check PCI compliance and compare with what you already found"` -> assert the subgraph recalls Turn 1's SOC2 finding from its own checkpointed private state (`len(checked_controls) == 2`) without storing raw subagent messages in the parent's `DueDiligenceState`!
