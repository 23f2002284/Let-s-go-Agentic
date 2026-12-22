"""State schemas and RemainingSteps guard (v7 — zero live clients in state!)."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.managed import RemainingSteps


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
    category: str
    mark_vendor_fraud: bool
    force_budget_loops: int


class ClaimOutput(TypedDict):
    invoice_id: str
    vendor: str
    amount_usd: float
    status: str
    payout_ref: str
    executive_memo: str
    flags: list[str]
    risk_score: float
    audit_log: list[dict[str, Any]]
    vendor_history_hits: int
    budget_truncated: bool


class ClaimState(TypedDict, total=False):
    invoice_id: str
    vendor: str
    amount_usd: float
    category: str
    mark_vendor_fraud: bool
    force_budget_loops: int
    loop_count: int
    policy_rule: dict[str, Any]
    vendor_history_hits: int
    status: str
    payout_ref: str
    executive_memo: str
    budget_truncated: bool
    audit_log: Annotated[list[dict[str, Any]], operator.add]
    flags: Annotated[list[str], merge_unique_sorted]
    risk_score: Annotated[float, max_risk]
    remaining_steps: RemainingSteps
