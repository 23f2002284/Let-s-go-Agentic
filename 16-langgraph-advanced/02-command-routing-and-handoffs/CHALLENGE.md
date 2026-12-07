# Challenge 16-02 · Inventory ↔ Carrier ↔ Customs Handoff with Escalation

> **Domain:** Supply-Chain Logistics Swarm · **Builds on:** [main.py](main.py)

## Why This Matters

Real multi-agent swarms aren't strictly one-way (`A -> B -> C`): a Carrier agent might discover a warehouse stock mismatch and hand back to Inventory (`Carrier -> Inventory`), or Customs might request a Carrier route change (`Customs -> Carrier` via `Command.PARENT`). Without hop-limit guards, bidirectional hand-offs can ping-pong forever!

## Your Mission

1. **Enable Bidirectional `Command(goto=...)` Hand-Offs:**
   - Allow `carrier_agent` to hand back to `inventory_agent` (`Command(goto="inventory_agent")`) if requested weight exceeds air-freight allocation and needs warehouse splitting.
   - Allow `customs_clearance` to jump back to `carrier_agent` via `Command(graph=Command.PARENT, goto="carrier_agent")` if a port embargo requires re-routing via sea/rail instead of air.
2. **Anti-Ping-Pong Hop Counter:**
   - Track `hop_count: int` and `max_hops: int = 5` in `LogisticsState`.
   - Any agent hitting `hop_count >= max_hops` must route immediately via `Command(goto="escalate_ops")` (or `Command(graph=Command.PARENT, goto="escalate_ops")`) rather than looping.
3. **Verification:**
   - Test a normal split-warehouse shipment (`Inventory -> Carrier -> Inventory -> Carrier -> Customs -> Dispatch`) AND a forced ping-pong loop that hits `max_hops=5` and escalates cleanly.
