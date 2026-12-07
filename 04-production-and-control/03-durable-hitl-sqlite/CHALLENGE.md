# Challenge 04-03 · Multi-Approver Async Resume & Rejection Edit Loop

> **Domain:** FinOps Wire Approval · **Builds on:** [main.py](main.py)

## Why This Matters

In real enterprise FinOps systems, a `$100,000+` wire transfer can't be approved by a single person, and rejected transfers often need a minor edit (e.g., capping the amount or fixing a memo) rather than throwing away the entire workflow.

## Your Mission

1. **Tiered Multi-Approver Gate:**
   - Wires `<= $10,000`: auto-approved (`0` interrupts).
   - Wires `$10,001 – $50,000`: require **1** human approval (`Finance Manager`).
   - Wires `> $50,000`: require **2 sequential approvals** (`Finance Manager` → `VP FinOps`), each via its own durable `interrupt()` call across separate subprocess resumes, recording both approvers in `approval_chain: list[dict]`.
2. **Rejection Edit Loop (`"edit"` decision):**
   - Extend the `Command(resume=...)` payload to accept `{"action": "approve" | "reject" | "edit", "edited_amount_usd": float | None, "note": str}`.
   - If `"edit"` is chosen, update the wire's `amount_usd` in graph state and loop back to re-evaluate the tier threshold (e.g., lowering `$60,000` to `$9,500` should auto-approve without a 2nd VP sign-off!).
3. **Verification:**
   - Write a `pytest` or verification script proving a `$75,000` wire pauses twice across separate SQLite-backed runs, and an `"edit"` down to `$8,000` settles without requiring the second approver.
