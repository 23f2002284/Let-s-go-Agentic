"""Node functions for ClaimFlow Desk (v0 starter skeleton)."""

from __future__ import annotations

from .state import ClaimState


def parse_claim(state: ClaimState) -> dict:
    """Node 1: Extract a ParsedClaim from state['raw_text'] via live gemini-3.8-flash.

    Return ONLY the changed keys (partial update). Do NOT mutate `state` in place.
    """
    raise NotImplementedError("TODO(v0): Implement parse_claim using ChatGoogleGenerativeAI(model=MODEL_NAME).")


def draft_decision(state: ClaimState) -> dict:
    """Node 2: Set status='pending_review', internal draft_notes, and public summary.

    Return ONLY the changed keys (partial update).
    """
    raise NotImplementedError("TODO(v0): Implement draft_decision returning status, draft_notes, and summary.")
