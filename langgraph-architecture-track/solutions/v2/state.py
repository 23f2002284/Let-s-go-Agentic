"""State schemas and reducers (v2)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


def merge_unique_sorted(left: list[str] | None, right: list[str] | None) -> list[str]:
    """Pure, associative, None-safe reducer merging unique flag names in sorted order."""
    return sorted(set(left or []) | set(right or []))


def max_risk(left: float | None, right: float | None) -> float:
    """Pure, associative, None-safe monotonic risk reducer clamped to [0.0, 1.0]."""
    lval = 0.0 if left is None else float(left)
    rval = 0.0 if right is None else float(right)
    return min(1.0, max(0.0, lval, rval))


class ClaimInput(TypedDict, total=False):
    """Input schema for v2 claim processing."""

    invoice_id: str
    vendor: str
    amount_usd: float
    country: str
    justification: str
    flags: list[str]
    risk_score: float
    max_revisions: int


class ClaimOutput(TypedDict):
    """Public output receipt for v2."""

    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    summary: str
    compliance_memo: str
    revision_count: int
    flags: list[str]
    risk_score: float
    audit_log: list[dict[str, Any]]


class ClaimState(TypedDict, total=False):
    """Internal working state for v2."""

    invoice_id: str
    vendor: str
    amount_usd: float
    country: str
    justification: str
    compliance_memo: str
    critic_feedback: str
    revision_count: int
    max_revisions: int
    status: str
    summary: str
    audit_log: Annotated[list[dict[str, Any]], operator.add]
    flags: Annotated[list[str], merge_unique_sorted]
    risk_score: Annotated[float, max_risk]
