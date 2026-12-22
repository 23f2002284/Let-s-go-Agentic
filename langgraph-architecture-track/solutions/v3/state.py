"""State schemas, private Send worker payload, and reducers (v3)."""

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


class CheckWorkerInput(TypedDict):
    """Isolated private input payload sent to ONE parallel run_check worker."""

    check_name: str
    invoice_id: str
    vendor: str
    amount_usd: float
    country: str


class ClaimInput(TypedDict, total=False):
    """Offline claim input for v3 fan-out testing."""

    invoice_id: str
    vendor: str
    amount_usd: float
    country: str
    skip_checks: bool
    flags: list[str]
    risk_score: float


class ClaimOutput(TypedDict):
    """Public receipt exposing aggregated parallel check outcomes."""

    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    summary: str
    check_results: list[dict[str, Any]]
    flags: list[str]
    risk_score: float
    audit_log: list[dict[str, Any]]


class ClaimState(TypedDict, total=False):
    """Internal working state for v3 parallel map-reduce."""

    invoice_id: str
    vendor: str
    amount_usd: float
    country: str
    skip_checks: bool
    status: str
    summary: str
    check_results: Annotated[list[dict[str, Any]], operator.add]
    audit_log: Annotated[list[dict[str, Any]], operator.add]
    flags: Annotated[list[str], merge_unique_sorted]
    risk_score: Annotated[float, max_risk]
