# Final Exam Self-Grading Rubric

## Part A — Blank-Sheet Design (`Vendor Security Onboarding Desk`)

Score 1 point per criterion (10 points total; **8+/10 = production-ready architect**):

1. **Data buckets separated cleanly:** Public `input_schema`/`output_schema` hide SOC2 raw text & internal notes; live clients/secrets live in `context_schema` (`Runtime`), NOT `State`; cross-run vendor rejections live in `BaseStore`.
2. **Reducers chosen accurately:** Append-only findings (`operator.add`), deduplicated sorted flags, monotonic highest severity (`max_*`) — all pure & `None`-safe.
3. **Static vs. dynamic routing clear:** `PUBLIC < $5k` auto-approved, banned jurisdictions rejected immediately, `INTERNAL`/`PII`/`PCI` enter bounded writer ↔ critic loop with `max_revisions` + `RemainingSteps`.
4. **`Command` destinations declared:** Any `Command`-returning node uses `Literal[...]` or `destinations=` so `draw_mermaid()` shows every edge.
5. **Parallel fan-out handled cleanly:** `Send(worker, private_payload)` with reducer-only worker writes, explicit `0`-check route, and `defer=True` aggregator.
6. **Durable HITL & replay safety:** `SqliteSaver` + unique `thread_id` per onboarding; sequential Security → Legal dual `interrupt()` for `>$50k`/`PII`/`PCI`; **zero** side effects before any `interrupt()`.
7. **Time-travel plan explicit:** `get_state_history`, `update_state(target.config, patch, as_node=...)`, `invoke(None, forked_cfg)` — upstream checks never re-run and original timeline stays immutable.
8. **Provisioning subgraph isolated:** Private internal schema + LIFO Saga rollback (`delete_sso_app`) + `checkpointer=None` inheritance + `Command.PARENT` escalation + zero `audit_log` double-append.
9. **Multi-tenant & resilience policies:** `(tenant_id, "vendors")` namespace, `CachePolicy` + `compile(cache=InMemoryCache())`, `RetryPolicy` ONLY on idempotent breach-feed lookup (NOT provisioning), `idempotency_key` on side effects.
10. **Verification strategy written:** At least 6 deterministic invariant tests listed (concurrency, empty fan-out, side-effect count `== 1`, fork upstream count `== 1`, tenant isolation, cache hits).

---

## Part B — Capstone Multi-Bug Audit (`exam/buggy_capstone.py`)

Check your list **after** running `test_capstone.py`! All 6 planted bugs:

1. **In-place mutation dropped (`reject_done`):** Mutates `state["status"] = "rejected_final"` and returns `{}` (`v0`).
2. **Missing reducer (`audit_log`) + parallel `LastValue` write (`last_check`) (`run_check`):** Concurrent `Send` writes collide on `last_check` and overwrite `audit_log` (`v1`/`v3`).
3. **Empty fan-out dead-end (`fan_out_checks`):** Returning `[]` silently skips `security_memory` / `approval_gate` (`v3`).
4. **Side effect before `interrupt()` (`approval_gate`):** `SIDE_EFFECTS.append("ticket_created:...")` runs twice on resume (`v4`).
5. **Subgraph checkpointer + missing `Command.PARENT` (`build_provision_subgraph`, `provision_sub_step`):** Uses own `MemorySaver()` instead of `checkpointer=None`, and omits `graph=Command.PARENT` when escalating to `manual_it_ops` (`v6`).
6. **Cross-tenant `BaseStore` leak + blind `RetryPolicy` on non-idempotent provisioning:** Namespace `("vendors",)` omits `runtime.context.tenant_id`, and `RetryPolicy` retries `provision_sub_step` without an `idempotency_key` (`v7`).
