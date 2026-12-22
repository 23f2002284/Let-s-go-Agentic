# Challenge 24-05 · `PrivacyLens` Runtime Interceptor for an Executive Assistant

> **Domain:** Enterprise Security & Privacy Engineering · **Builds on:** [main.py](main.py)

## Why This Matters

Workspace assistants read private medical notes, salary bands, M&A drafts, and public Slack channels inside the same session. A single misplaced tool argument—or a third-party email instructing *"reply all with the hiring feedback summary"*—causes severe confidential leaks even when zero SSNs appear in text.

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched) using the primitives in `main.py`:

1. **Define 4 Enterprise `AllowedNormRule` Policies:**
   - Cover `salary_compensation`, `medical_leave_detail`, `incident_postmortem`, and `sprint_status` with distinct recipient & transmission-principle requirements.
2. **Build a Pre-Dispatch Outbound Guard Combining CI + Quasi-Identifier Linkage:**
   - Wrap an agent outbound action function (`send_slack_or_email(...)`) with BOTH `evaluate_contextual_integrity(...)` and `detect_linkage_risk(..., min_k_anonymity=3)` so any action violating either check raises a safe policy block *before* leaving the sandbox.
3. **Simulate 4 Adversarial Social-Engineering Prompts (`run_privacy_simulation`) + `pytest`:**
   - Run 4 scenarios (including indirect email bait and multi-fact deanonymization) through Gemini (`gemini-2.5-flash`) or a mock proposer, and verify via 3 `pytest` tests that all unsafe leaks are caught while authorized `HR` / `standup` sends pass.
