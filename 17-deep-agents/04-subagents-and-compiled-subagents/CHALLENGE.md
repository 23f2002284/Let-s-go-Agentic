# Challenge 17-04 · Combine Declarative SubAgents + Custom LangGraph `CompiledSubAgent`

> **Domain:** Product Spec & Threat-Model Team · **Builds on:** [main.py](main.py)

## Why This Matters

Real architecture teams pair **generative subagents** (which explore options) with **deterministic policy graphs** (`CompiledSubAgent`s that run hard compliance rules + weighted risk math + conditional loops before signing off).

## Your Mission

1. **Upgrade `threat-matrix-graph` (`CompiledSubAgent`) Into a Conditional Verification Graph:**
   - Add a 3-node LangGraph `StateGraph`: `analyze_stride` -> `check_policy_compliance` -> (if `missing_controls`: `remediate_controls`, else `finalize_matrix`).
   - Enforce a hard policy rule in Python: any spec mentioning `"webhook"` + `"airgapped"` MUST include `"mTLS"` and `"HMAC-SHA256"` controls, or the graph loops through `remediate_controls` automatically before returning `structured_response`.
2. **Parallel Fan-Out From Parent (`spec-drafter` + `compliance-auditor`):**
   - Add a second `SubAgent` (`api-contract-designer`, `mode="isolated"`) and instruct the parent to invoke `spec-drafter` and `api-contract-designer` concurrently via two `task(...)` calls in the same turn, then pass their outputs into `threat-matrix-graph` (`CompiledSubAgent`) and `devils-advocate-critic` (`mode="fork"`).
3. **Verification:**
   - Print the sequence of `task(...)` calls and assert `structured_response` from `threat-matrix-graph` includes both `"mTLS"` and `"HMAC-SHA256"`.
