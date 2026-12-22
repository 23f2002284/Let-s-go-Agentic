"""Contract tests for Module 05 (v5) — Time-Travel Debugging & Immutable Forking."""

from __future__ import annotations

from pathlib import Path

from claimflow.forensics import find_checkpoint_before, fork_and_replay, list_history
from claimflow.graph import build_app
from langgraph.checkpoint.sqlite import SqliteSaver


def test_fork_replays_downstream_without_rerunning_upstream(tmp_path: Path) -> None:
    db = tmp_path / "timetravel.sqlite3"
    score_calls = 0

    def buggy_scorer(_state):
        nonlocal score_calls
        score_calls += 1
        return 0.92

    cfg = {"configurable": {"thread_id": "claim-601"}}

    with SqliteSaver.from_conn_string(str(db)) as saver:
        app = build_app(checkpointer=saver, scorer=buggy_scorer)
        original = app.invoke(
            {"invoice_id": "INV-601", "vendor": "TrustedCo", "amount_usd": 3_200.0},
            config=cfg,
        )
        assert original["status"] == "rejected"
        assert score_calls == 1

        target = find_checkpoint_before(app, "claim-601", next_node="decide_claim")
        forked_cfg, forked = fork_and_replay(
            app,
            target_snapshot=target,
            patch={"risk_score": 0.25, "audit_log": [{"step": "forensic_patch", "new_score": 0.25}]},
            as_node="score_claim",
        )

        # Upstream scorer must NOT re-execute on forensic fork!
        assert score_calls == 1
        assert forked["status"] == "paid"
        assert forked["payout_ref"] == "PAY-INV-601"
        assert forked["risk_score"] == 0.25
        assert any(e["step"] == "forensic_patch" for e in forked["audit_log"])

        # Original timeline snapshot remains preserved in history!
        history = list_history(app, "claim-601")
        assert len(history) > 4
        assert any(s.values.get("status") == "rejected" for s in history)
        assert forked_cfg["configurable"]["checkpoint_id"] != target.config["configurable"]["checkpoint_id"]
