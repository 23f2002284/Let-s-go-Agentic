"""Time-travel forensics & branching fork helpers for ClaimFlow Desk (v5)."""

from __future__ import annotations

from typing import Any


def list_history(app: Any, thread_id: str) -> list[Any]:
    """Return all saved StateSnapshots for a thread (newest first)."""
    cfg = {"configurable": {"thread_id": thread_id}}
    return list(app.get_state_history(cfg))


def find_checkpoint_before(app: Any, thread_id: str, next_node: str) -> Any:
    """Locate the snapshot immediately before ``next_node`` is scheduled to execute."""
    for snapshot in list_history(app, thread_id):
        if next_node in snapshot.next:
            return snapshot
    raise LookupError(f"No checkpoint found before node {next_node!r} on thread {thread_id!r}")


def fork_and_replay(
    app: Any,
    target_snapshot: Any,
    patch: dict[str, Any],
    as_node: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Fork a historical checkpoint with ``patch`` and replay strictly downstream.

    Key invariants:
    - Uses ``target_snapshot.config`` (contains ``checkpoint_id``), NOT bare ``thread_id``.
    - Passes explicit ``as_node`` so LangGraph routes the right downstream edges.
    - Resumes with ``app.invoke(None, forked_cfg)`` (NOT initial input!) so upstream never re-runs.
    """
    forked_cfg = app.update_state(target_snapshot.config, patch, as_node=as_node)
    result = app.invoke(None, config=forked_cfg)
    return forked_cfg, result
