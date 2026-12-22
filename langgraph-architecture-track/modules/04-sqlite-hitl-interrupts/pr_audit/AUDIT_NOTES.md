# Audit Notes 04 — Root Causes & How to Spot Them

1. **Side effect before `interrupt()`**
   - *Bug:* `EXTERNAL_AUDIT_WRITES.append(...)` ran *before* `interrupt(...)`. On resume, Pregel restarts `approval_node` from line 1 to replay up to `interrupt()` — charging `INV-900` **twice**.
   - *Fix:* Put side effects **after** `interrupt()` or (better!) in a separate downstream node.

2. **Hardcoded `thread_id="default"`**
   - *Bug:* Every claim shares the same checkpoint thread, corrupting concurrent/sequential runs.
   - *Fix:* Key `thread_id` uniquely per claim/entity (e.g. `f"claim-{invoice_id}"`).

3. **Plain dict instead of `Command(resume=...)`**
   - *Bug:* `app.invoke({"approved": approve}, cfg)` treats the dict as a fresh graph start instead of delivering the interrupt resume value, leaving the workflow paused again.
   - *Fix:* Always resume interrupts with `app.invoke(Command(resume={"approved": approve}), config=cfg)`.
