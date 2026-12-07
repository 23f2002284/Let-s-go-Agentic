# Lesson 17-04 · SubAgents (`isolated` vs `fork`) & `CompiledSubAgent`

> **Domain:** Product Spec & Threat-Model Team · **Concepts:** `SubAgent(mode="isolated")`, `SubAgent(mode="fork")`, `CompiledSubAgent`, Structured Subagent `response_format`, `task()` Delegation

Demonstrates all three delegation modes inside `create_deep_agent(..., subagents=[...])`:
1. **`SubAgent` (`mode="isolated"`, default):** `spec-drafter` starts with a clean context containing only the delegated task brief and returns a typed `SpecSummary`.
2. **`CompiledSubAgent`:** `threat-matrix-graph` wraps a custom 2-node LangGraph `StateGraph` (`extract_stride_controls` → `compute_risk_score`) that writes `structured_response` (`ThreatMatrix`) back to the parent.
3. **`SubAgent` (`mode="fork"`):** `devils-advocate-critic` inherits the parent's conversation history & state so it can audit both the parent's initial constraints (`EU-only airgapped VPC`) and prior subagent outputs without re-transmitting them.

## Files

- `main.py` — Coordinates `spec-drafter` (isolated), `threat-matrix-graph` (`CompiledSubAgent`), and `devils-advocate-critic` (`fork`) to produce a Product Spec & STRIDE Threat Model for a Zero-Trust Webhook Relay.
- `CHALLENGE.md` — Unsolved follow-up challenge combining declarative `SubAgent`s with a stateful multi-node `CompiledSubAgent` validator.

## How to Run

```bash
python 17-deep-agents/04-subagents-and-compiled-subagents/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Delegate spec drafting (`isolated`), custom LangGraph STRIDE scoring (`CompiledSubAgent`), and adversarial review (`fork`) via `task(...)`, verifying structured outputs and parent-context inheritance.
2. **What Can Go Wrong:**
   - **Missing `'messages'` key in `CompiledSubAgent` state:** Every `CompiledSubAgent` runnable must accept and return `messages` (and optionally `structured_response`) so `SubAgentMiddleware` can extract its reply back to the parent.
   - **Using `mode="fork"` with `skills=`:** Forked subagents keep the parent's system prompt prefix for cache reuse and forbid setting custom `skills`.
   - **Overusing `mode="fork"` for independent research:** Isolated subagents keep noisy scratch work out of each worker; reserve `mode="fork"` for critics/reviewers that genuinely need the parent's prior conversation.
3. **Success Criteria:**
   - Parent invokes all 3 subagents via `task` (`spec-drafter`, `threat-matrix-graph`, `devils-advocate-critic`).
   - `devils-advocate-critic` (`mode="fork"`) catches an edge case tied to the parent's constraint (`EU-only airgapped VPC` / `no external SaaS KMS`) even without repeating it in the `task()` description.

## What We Learned (Observed From Live Run)

- **All three delegation models interoperate cleanly:** Parent delegated sequentially to `spec-drafter` (`SubAgent`, isolated), `threat-matrix-graph` (`CompiledSubAgent` returning `ThreatMatrix`), and `devils-advocate-critic` (`SubAgent`, `mode="fork"`) via `task(...)`.
- **`mode="fork"` caught real airgap blind spots without re-prompting:** Inheriting parent conversation history enabled `devils-advocate-critic` to flag EU-airgapped NTP clock-skew (`±30s` HMAC replay windows), DNS sinkholing, and local PKCS#11 HSM key-rotation deadlock on queued payloads.
- Conditional `CompiledSubAgent` remediation + parallel subagent challenge saved in [CHALLENGE.md](CHALLENGE.md).
