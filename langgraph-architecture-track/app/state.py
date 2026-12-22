"""State schemas for ClaimFlow Desk (v0 starter skeleton).

Read modules/00-linear-stategraph/SPEC.md before editing.
"""

from __future__ import annotations

from typing import TypedDict


class ClaimInput(TypedDict):
    """Public inbox schema accepted by the graph caller."""

    raw_text: str


class ClaimOutput(TypedDict):
    """Public outbox receipt returned to the caller (hide raw_text & draft_notes!)."""

    # TODO(v0): Define the exact public output keys:
    # invoice_id, vendor, amount_usd, status, summary
    invoice_id: str


class ClaimState(TypedDict):
    """Internal working folder shared across ClaimFlow Desk nodes."""

    # TODO(v0): Add all internal fields required across parse_claim and draft_decision.
    # Remember: raw_text and draft_notes belong here, NOT in ClaimOutput.
    raw_text: str
