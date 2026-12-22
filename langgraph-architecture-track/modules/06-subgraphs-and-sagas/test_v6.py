"""Contract tests for Module 06 (v6) — Nested Subgraphs, Private Schema & Saga Rollback."""

from __future__ import annotations

from pathlib import Path

from claimflow.graph import build_app
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command


def test_happy_path_settlement_isolates_private_schema_and_avoids_double_log() -> None:
    app = build_app()
    out = app.invoke(
        {"invoice_id": "INV-701", "vendor": "CloudCo", "amount_usd": 4_200.0},
    )
    assert out["status"] == "paid"
    assert out["payout_ref"] == "WIRE-INV-701"
    assert out["compensations_executed"] == []
    # Private subgraph plumbing MUST NOT leak into parent output
    assert "compensation_stack" not in out
    assert "internal_attempts" not in out
    assert "wire_ref" not in out
    # Parent intake_claim must appear strictly ONCE (no operator.add double-append!)
    intake_hits = [e for e in out["audit_log"] if e["step"] == "parent.intake_claim"]
    assert len(intake_hits) == 1


def test_partial_failure_runs_lifo_saga_rollback_and_command_parent() -> None:
    app = build_app()
    out = app.invoke(
        {
            "invoice_id": "INV-702",
            "vendor": "CloudCo",
            "amount_usd": 9_000.0,
            "fail_stage": "emit_receipt",
        },
    )
    assert out["status"] == "manual_reconciliation"
    assert out["payout_ref"] == "ROLLED_BACK"
    # LIFO unwind: wire was submitted after funds reserved -> void_wire THEN release_funds!
    assert out["compensations_executed"] == ["void_wire", "release_funds"]
    assert "SETTLEMENT_ROLLED_BACK" in out["flags"]
    assert any(e["step"] == "parent.manual_reconciliation" for e in out["audit_log"])
    assert not any(e["step"] == "parent.finalize_claim" for e in out["audit_log"])


def test_nested_subgraph_interrupt_inherits_parent_sqlite_checkpointer(tmp_path: Path) -> None:
    db = tmp_path / "subgraph.sqlite3"
    cfg = {"configurable": {"thread_id": "claim-703"}}

    with SqliteSaver.from_conn_string(str(db)) as saver1:
        app1 = build_app(checkpointer=saver1)
        paused = app1.invoke(
            {
                "invoice_id": "INV-703",
                "vendor": "SecurePay",
                "amount_usd": 12_000.0,
                "require_confirm": True,
            },
            config=cfg,
        )
        assert "__interrupt__" in paused
        assert paused["__interrupt__"][0].value["stage"] == "settlement_confirm"
        state_with_sub = app1.get_state(cfg, subgraphs=True)
        assert state_with_sub.tasks and state_with_sub.tasks[0].state is not None

    with SqliteSaver.from_conn_string(str(db)) as saver2:
        app2 = build_app(checkpointer=saver2)
        res = app2.invoke(Command(resume={"confirmed": False}), config=cfg)

    assert res["status"] == "manual_reconciliation"
    assert res["compensations_executed"] == ["release_funds"]
