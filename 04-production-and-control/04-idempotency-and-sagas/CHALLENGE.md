# Challenge 04-04 · Double-Retry Stress Test & Partial-Failure Rollback Verification

> **Domain:** E-Commerce Fulfillment · **Builds on:** [main.py](main.py)

## Why This Matters

In production, network timeouts hit *both* forward steps (`charge_payment`) and compensating steps (`refund_payment`). If your Saga rollback itself is interrupted and retried, or if two concurrent workers race on the same `order_id`, subtle double-charges or leaked inventory happen unless you test those failure modes explicitly.

## Your Mission

1. **Simulate Flaky Network Timeouts (Post-Commit Failure):**
   - Wrap `charge_payment` and `refund_payment` with a fault injector that succeeds on the backend gateway on attempt 1, then raises a simulated `TimeoutError` *before* returning to the caller — forcing the caller to retry with the same `idempotency_key`.
2. **Mid-Rollback Crash & Resume:**
   - Simulate a failure during `refund_payment` on the first rollback attempt, then re-run compensation and prove neither `refund_payment` nor `release_inventory` executes twice.
3. **Automated `pytest` Verification:**
   - Add a `test_saga.py` suite asserting:
     - `gateway.charge_count == 1` even after 3 retries of `charge_payment`
     - `gateway.refund_count == 1` even after retrying a crashed Saga rollback
     - `gateway.stock[sku]` returns to its exact starting inventory after a `schedule_shipment` failure.
