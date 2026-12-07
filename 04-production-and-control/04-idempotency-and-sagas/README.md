# Lesson 04-04 · Idempotency Keys & Saga Compensating Rollbacks

> **Domain:** E-Commerce Fulfillment · **Concepts:** Deterministic `idempotency_key` Ledger, Exactly-Once Side Effects, Reverse Saga Compensation

Demonstrates how to make side-effecting agent tools safe under retries and partial failures. A SQLite-backed **idempotency ledger** guarantees that retrying `reserve_inventory` or `charge_payment` returns the original receipt without repeating the side effect, while a **Saga rollback node** runs compensating actions (`refund_payment` → `release_inventory`) in reverse order when a downstream step fails.

## Files

- `main.py` — Runs two E-Commerce fulfillment scenarios backed by an in-process gateway simulator + SQLite idempotency ledger (`saga_ledger.sqlite3`):
  1. **Duplicate-Retry Safety:** Completes `ORD-1001`, then replays `charge_payment` with the same `idempotency_key` and proves the gateway charge counter stays at `1`.
  2. **Partial Failure + Reverse Saga Rollback:** `ORD-1002` reserves inventory and charges payment, fails at `schedule_shipment`, and rolls back `refund_payment` then `release_inventory`.
- `CHALLENGE.md` — Unsolved follow-up challenge for double-retry stress testing and partial-failure rollback verification.

## How to Run

```bash
python 04-production-and-control/04-idempotency-and-sagas/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Derive deterministic `idempotency_key`s per `(order_id, step)`, persist receipts in a durable SQLite ledger, and execute compensating rollbacks in strict LIFO order whenever any fulfillment step fails.
2. **What Can Go Wrong:**
   - **Random UUID keys per retry:** Generating `uuid4()` inside the retry wrapper creates a *new* key on every attempt and completely defeats idempotency. Keys must be deterministic from business identity (`order_id` + `step`).
   - **Non-idempotent compensations:** If `refund_payment` crashes mid-rollback and retries without its own `idempotency_key`, you can double-refund the customer.
   - **Wrong rollback order:** Releasing inventory or cancelling orders before refunding/voiding downstream dependencies leaves inconsistent state.
3. **Success Criteria:**
   - Replaying `charge_payment` for `ORD-1001` returns `"replayed": True` and keeps actual gateway charges at `1`.
   - When `ORD-1002` fails during `schedule_shipment`, `refund_payment` executes before `release_inventory`, restoring initial stock and net payment balance to `$0.00`.

## What We Learned (Observed From Live Run)

- **Duplicate retry safety proven:** Replaying `ORD-1001`'s `charge_payment` with deterministic key `ORD-1001:charge_payment:38394537723d` returned `replayed=True` from SQLite while keeping `gateway.charge_calls` at `1`.
- **Reverse LIFO Saga cleanup:** When `ORD-1002` failed at `schedule_shipment` (`EMBARGOED-ZONE`), `compensate_saga` executed `refund_payment` (`REF-PAY-ORD-1002`) before `release_inventory` (`RES-ORD-1002`), restoring `EDGE-NODE-B2` stock to `10` and leaving `net_charged_usd=$3,200.00` (only `ORD-1001`).
- Double-retry & mid-rollback stress test saved in [CHALLENGE.md](CHALLENGE.md).
