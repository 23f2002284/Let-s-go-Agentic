"""Contract tests for Module 04 (v4) — SqliteSaver, Dual interrupt() & Replay Safety."""

from __future__ import annotations

from pathlib import Path

from claimflow.graph import build_app
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command


def test_auto_approve_under_1000(tmp_path: Path) -> None:
    db = tmp_path / "claims.sqlite3"
    effects: list[dict] = []
    with SqliteSaver.from_conn_string(str(db)) as saver:
        app = build_app(checkpointer=saver, side_effect_recorder=effects.append)
        out = app.invoke(
            {"invoice_id": "INV-501", "vendor": "PaperCo", "amount_usd": 450.0},
            config={"configurable": {"thread_id": "claim-501"}},
        )
    assert out["status"] == "paid"
    assert len(effects) == 1
    assert out["approvals"][0]["role"] == "policy_auto"


def test_single_approval_survives_reconstructed_sqlite_app(tmp_path: Path) -> None:
    db = tmp_path / "claims.sqlite3"
    effects: list[dict] = []
    cfg = {"configurable": {"thread_id": "claim-502"}}

    # Instance 1 pauses and exits
    with SqliteSaver.from_conn_string(str(db)) as saver1:
        app1 = build_app(checkpointer=saver1, side_effect_recorder=effects.append)
        paused = app1.invoke(
            {"invoice_id": "INV-502", "vendor": "DesignCo", "amount_usd": 5_000.0},
            config=cfg,
        )
        assert "__interrupt__" in paused
        assert paused["__interrupt__"][0].value["role"] == "manager"

    # Brand-new Instance 2 resumes from SQLite disk state
    with SqliteSaver.from_conn_string(str(db)) as saver2:
        app2 = build_app(checkpointer=saver2, side_effect_recorder=effects.append)
        snap = app2.get_state(cfg)
        assert snap.tasks and snap.tasks[0].interrupts
        final = app2.invoke(
            Command(resume={"approved": True, "approver": "mgr@acme.io", "note": "Looks good"}),
            config=cfg,
        )

    assert final["status"] == "paid"
    assert len(effects) == 1  # Strictly ONCE across pause + resume!


def test_dual_sequential_approvals_and_thread_isolation(tmp_path: Path) -> None:
    db = tmp_path / "claims.sqlite3"
    effects: list[dict] = []
    cfg_a = {"configurable": {"thread_id": "claim-503-a"}}
    cfg_b = {"configurable": {"thread_id": "claim-503-b"}}

    with SqliteSaver.from_conn_string(str(db)) as saver:
        app = build_app(checkpointer=saver, side_effect_recorder=effects.append)

        p1 = app.invoke(
            {"invoice_id": "INV-503A", "vendor": "CloudScale", "amount_usd": 25_000.0},
            config=cfg_a,
        )
        assert p1["__interrupt__"][0].value["role"] == "finance_vp"

        # Separate thread B rejected independently without polluting thread A!
        p_b = app.invoke(
            {"invoice_id": "INV-503B", "vendor": "SketchyCo", "amount_usd": 4_000.0},
            config=cfg_b,
        )
        assert p_b["__interrupt__"][0].value["role"] == "manager"
        res_b = app.invoke(
            Command(resume={"approved": False, "approver": "mgr@acme.io", "note": "Missing PO"}),
            config=cfg_b,
        )
        assert res_b["status"] == "rejected"

        # Resume thread A step 1 (finance_vp) -> pauses at step 2 (compliance_officer)
        p2 = app.invoke(
            Command(resume={"approved": True, "approver": "vp@acme.io", "note": "Budget ok"}),
            config=cfg_a,
        )
        assert "__interrupt__" in p2
        assert p2["__interrupt__"][0].value["role"] == "compliance_officer"
        assert len(effects) == 0

        # Resume thread A step 2 (compliance_officer) -> executes payout ONCE
        final_a = app.invoke(
            Command(resume={"approved": True, "approver": "comp@acme.io", "note": "W9 verified"}),
            config=cfg_a,
        )

    assert final_a["status"] == "paid"
    assert [a["role"] for a in final_a["approvals"]] == ["finance_vp", "compliance_officer"]
    assert len(effects) == 1
    assert effects[0]["invoice_id"] == "INV-503A"
