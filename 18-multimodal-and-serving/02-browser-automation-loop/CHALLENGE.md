# Challenge 18-02 · Multi-Step Local Web Form Automation & Visual Assertion

> **Domain:** E2E Web QA · **Builds on:** [main.py](main.py)

## Why This Matters

Real web apps aren't single-page happy paths: they span **2+ wizard steps**, enforce client-side validation (showing an inline red error banner if a field is invalid), and open modal confirmations before committing state.

## Your Mission

1. **Upgrade the Local Portal to a 2-Step Incident Wizard + Validation Trap:**
   - **Step 1:** Service + Severity + Assignee email -> `"Next: Verify Impact"` button (`#next-btn`).
     - Validation rule: if the email does not end in `@acme.io`, show a red inline error `#step1-error` (`"Only @acme.io emails permitted"`) and stay on Step 1!
   - **Step 2:** Impact summary textarea (`#impact-notes`) + `"Submit Ticket"` (`#submit-btn`) -> reveals the final green confirmation card.
2. **Test Error Recovery in the Browser Loop:**
   - Give the agent an initial prompt with a non-acme email (`dev@gmail.com`) and tell it: *"If the page displays a validation error, read the error message and retry with `oncall@acme.io`."*
3. **Verify Both Visual States:**
   - Assert the agent saw `#step1-error` on step 1, recovered with `oncall@acme.io`, advanced through Step 2, and `QAVerdict.passed is True` on the final confirmation screenshot!
