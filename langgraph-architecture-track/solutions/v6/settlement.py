"""Isolated Settlement Subgraph with private schema, LIFO Saga rollback & Command.PARENT."""

from __future__ import annotations

import operator
from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class SettlementInput(TypedDict, total=False):
    """Boundary fields read from parent ClaimState."""

    invoice_id: str
    vendor: str
    amount_usd: float
    fail_stage: str
    require_confirm: bool


class SettlementOutput(TypedDict, total=False):
    """Boundary delta emitted back to parent ClaimState.

    Notice we deliberately omit ``compensation_stack`` and ``internal_attempts``
    so internal subgraph plumbing never leaks into the parent schema, AND we do
    NOT pass parent ``audit_log`` into the subgraph (zero double-appending!).
    """

    status: str
    payout_ref: str
    compensations_executed: list[str]
    audit_log: Annotated[list[dict[str, Any]], operator.add]


class SettlementState(TypedDict, total=False):
    """Private internal state owned exclusively by the settlement subgraph."""

    invoice_id: str
    vendor: str
    amount_usd: float
    fail_stage: str
    require_confirm: bool
    wire_ref: str
    compensation_stack: Annotated[list[str], operator.add]
    compensations_executed: list[str]
    internal_attempts: int
    status: str
    payout_ref: str
    audit_log: Annotated[list[dict[str, Any]], operator.add]


def reserve_funds(state: SettlementState) -> dict:
    """Step 1: Reserve funds and push LIFO compensation onto private stack."""
    return {
        "internal_attempts": int(state.get("internal_attempts", 0)) + 1,
        "compensation_stack": ["release_funds"],
        "audit_log": [{"step": "settlement.reserve_funds"}],
    }


def submit_wire(
    state: SettlementState,
) -> Command[Literal["emit_receipt", "saga_rollback"]]:
    """Step 2: Optional nested interrupt + simulated wire submission."""
    if state.get("require_confirm"):
        confirm = interrupt(
            {
                "stage": "settlement_confirm",
                "invoice_id": state.get("invoice_id", ""),
                "amount_usd": state.get("amount_usd", 0.0),
            }
        )
        if not confirm.get("confirmed", False):
            return Command(
                goto="saga_rollback",
                update={"audit_log": [{"step": "settlement.confirm_denied"}]},
            )

    if state.get("fail_stage") == "submit_wire":
        return Command(
            goto="saga_rollback",
            update={"audit_log": [{"step": "settlement.submit_wire_failed"}]},
        )

    wire_ref = f"WIRE-{state.get('invoice_id', 'UNKNOWN')}"
    return Command(
        goto="emit_receipt",
        update={
            "wire_ref": wire_ref,
            "compensation_stack": ["void_wire"],
            "audit_log": [{"step": "settlement.submit_wire", "wire_ref": wire_ref}],
        },
    )


def emit_receipt(
    state: SettlementState,
) -> Command:
    """Step 3: Emit final receipt or trigger LIFO rollback if receipt step fails."""
    if state.get("fail_stage") == "emit_receipt":
        return Command(
            goto="saga_rollback",
            update={"audit_log": [{"step": "settlement.emit_receipt_failed"}]},
        )

    wire_ref = state.get("wire_ref", "")
    return Command(
        goto="finalize_claim",
        graph=Command.PARENT,
        update={
            "status": "settled",
            "payout_ref": wire_ref,
            "compensations_executed": [],
            "audit_log": [{"step": "settlement.emit_receipt", "payout_ref": wire_ref}],
        },
    )


def saga_rollback(state: SettlementState) -> dict:
    """Unwind compensation_stack strictly in reverse (LIFO) order."""
    stack = list(state.get("compensation_stack", []))
    executed = list(reversed(stack))
    return {
        "compensations_executed": executed,
        "audit_log": [{"step": "settlement.saga_rollback", "executed": executed}],
    }


def escalate_parent(state: SettlementState) -> Command:
    """Jump straight back to parent node ``manual_reconciliation`` via Command.PARENT."""
    executed = list(state.get("compensations_executed", []))
    return Command(
        goto="manual_reconciliation",
        graph=Command.PARENT,
        update={
            "status": "escalated_for_reconciliation",
            "payout_ref": "ROLLED_BACK",
            "compensations_executed": executed,
            "audit_log": [{"step": "settlement.escalate_parent", "executed": executed}],
        },
    )


def build_settlement_subgraph():
    """Compile settlement subgraph with checkpointer=None so it inherits parent checkpointer!"""
    sub = StateGraph(
        SettlementState,
        input_schema=SettlementInput,
        output_schema=SettlementOutput,
    )
    sub.add_node("reserve_funds", reserve_funds)
    sub.add_node("submit_wire", submit_wire)
    sub.add_node("emit_receipt", emit_receipt)
    sub.add_node("saga_rollback", saga_rollback)
    sub.add_node("escalate_parent", escalate_parent)

    sub.add_edge(START, "reserve_funds")
    sub.add_edge("reserve_funds", "submit_wire")
    sub.add_edge("saga_rollback", "escalate_parent")
    # Compile WITHOUT an independent MemorySaver so parent checkpointer manages nested interrupts.
    return sub.compile(checkpointer=None)
