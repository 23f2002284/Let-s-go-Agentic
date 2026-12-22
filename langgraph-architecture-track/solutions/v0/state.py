"""State schemas for ClaimFlow Desk (v0)."""

from __future__ import annotations

from typing import TypedDict


class ClaimInput(TypedDict):
    """Public inbox schema accepted by callers."""

    raw_text: str


class ClaimOutput(TypedDict):
    """Public outbox receipt — hides internal raw_text and draft_notes."""

    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    summary: str


class ClaimState(TypedDict):
    """Internal working state shared across nodes."""

    raw_text: str
    invoice_id: str
    vendor: str
    amount_usd: float
    currency: str
    category: str
    justification: str
    draft_notes: str
    status: str
    summary: str
