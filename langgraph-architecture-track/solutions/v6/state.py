"""Parent ClaimFlow Desk state schema (v6 — free of private settlement plumbing!)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


def merge_unique_sorted(left: list[str] | None, right: list[str] | None) -> list[str]:
    return sorted(set(left or []) | set(right or []))


class ClaimInput(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float
    fail_stage: str
    require_confirm: bool


class ClaimOutput(TypedDict):
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    payout_ref: str
    compensations_executed: list[str]
    audit_log: list[dict[str, Any]]
    flags: list[str]


class ClaimState(TypedDict, total=False):
    """Parent state — notice compensation_stack & internal_attempts do NOT live here!"""

    invoice_id: str
    vendor: str
    amount_usd: float
    fail_stage: str
    require_confirm: bool
    status: str
    payout_ref: str
    compensations_executed: list[str]
    audit_log: Annotated[list[dict[str, Any]], operator.add]
    flags: Annotated[list[str], merge_unique_sorted]
