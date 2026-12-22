"""State schemas and reducers (v4)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


def merge_unique_sorted(left: list[str] | None, right: list[str] | None) -> list[str]:
    return sorted(set(left or []) | set(right or []))


def max_risk(left: float | None, right: float | None) -> float:
    lval = 0.0 if left is None else float(left)
    rval = 0.0 if right is None else float(right)
    return min(1.0, max(0.0, lval, rval))


class ClaimInput(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float
    risk_score: float
    flags: list[str]


class ClaimOutput(TypedDict):
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    approvals: list[dict[str, Any]]
    payout_ref: str
    audit_log: list[dict[str, Any]]
    flags: list[str]
    risk_score: float


class ClaimState(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    approvals: Annotated[list[dict[str, Any]], operator.add]
    payout_ref: str
    rejection_reason: str
    audit_log: Annotated[list[dict[str, Any]], operator.add]
    flags: Annotated[list[str], merge_unique_sorted]
    risk_score: Annotated[float, max_risk]
