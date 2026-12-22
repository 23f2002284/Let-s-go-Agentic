"""State schemas and reducers (v5)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


def merge_unique_sorted(left: list[str] | None, right: list[str] | None) -> list[str]:
    return sorted(set(left or []) | set(right or []))


class ClaimInput(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float


class ClaimOutput(TypedDict):
    invoice_id: str
    vendor: str
    amount_usd: float
    risk_score: float
    status: str
    payout_ref: str
    flags: list[str]
    audit_log: list[dict[str, Any]]


class ClaimState(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float
    # Plain LastValue here so forensic update_state can cleanly correct a bad score!
    risk_score: float
    status: str
    payout_ref: str
    flags: Annotated[list[str], merge_unique_sorted]
    audit_log: Annotated[list[dict[str, Any]], operator.add]
