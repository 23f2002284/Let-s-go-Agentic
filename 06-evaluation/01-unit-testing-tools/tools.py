# WHY THIS FILE EXISTS:
# Phase 5.2.1 — Deterministic Agent Tools designed for clean unit testing.
# Each @tool keeps its LLM-facing signature minimal and validates inputs loudly,
# while delegating I/O (workspace lookup, file root) to clean test seams.

from __future__ import annotations

from pathlib import Path
from langchain_core.tools import tool

# Module-level seam so tests can point DOCS_ROOT to pytest's tmp_path without
# exposing internal filesystem paths in the LLM's tool schema.
DOCS_ROOT = (
    Path(__file__).resolve().parent.parent.parent / "05-rag" / "01-basic-rag" / "docs"
)


def _fetch_workspace_record(workspace_id: str) -> dict | None:
    """Internal API seam for workspace lookups (monkeypatched in unit tests)."""
    raise ConnectionError(
        f"Live PulseAPI workspace service is not configured for '{workspace_id}'."
    )


@tool
def calculate_overage_cost(
    events_used: int,
    plan_limit: int,
    rate_per_event: float = 0.002,
) -> dict:
    """Calculate monthly overage events and USD cost above a plan's included quota.

    Use this whenever you need exact billing overage math instead of mental arithmetic.

    Args:
        events_used: Total events sent during the billing period (must be >= 0).
        plan_limit: Events included in the plan's base allowance (must be >= 0).
        rate_per_event: USD charged per extra event (defaults to 0.002).

    Returns:
        Dictionary with overage_events and overage_cost_usd.
    """
    if events_used < 0 or plan_limit < 0 or rate_per_event < 0:
        raise ValueError("events_used, plan_limit, and rate_per_event must be >= 0.")

    overage_events = max(0, events_used - plan_limit)
    overage_cost_usd = round(overage_events * rate_per_event, 4)
    return {
        "overage_events": overage_events,
        "overage_cost_usd": overage_cost_usd,
    }


@tool
def lookup_workspace_plan(workspace_id: str) -> str:
    """Look up the active subscription plan and status for a PulseAPI workspace.

    Args:
        workspace_id: Workspace identifier starting with 'ws_' (e.g., 'ws_12345').

    Returns:
        Human-readable summary of the workspace plan and monthly quota.
    """
    cleaned = workspace_id.strip()
    if not cleaned.startswith("ws_") or len(cleaned) < 5:
        raise ValueError(
            "Invalid workspace_id: must start with 'ws_' and be at least 5 chars."
        )

    record = _fetch_workspace_record(cleaned)
    if record is None:
        raise LookupError(f"Workspace '{cleaned}' was not found.")

    return (
        f"Workspace {cleaned}: plan={record['plan']}, "
        f"limit={record['monthly_limit']} events, status={record['status']}"
    )


@tool
def read_doc_snippet(filename: str, max_chars: int = 300) -> str:
    """Read the opening snippet of a documentation file inside the allowed docs directory.

    Args:
        filename: Relative filename inside docs/ (e.g., 'webhooks.txt').
        max_chars: Maximum characters to return (1 to 2000).

    Returns:
        File text truncated to max_chars if longer.
    """
    if not filename or not filename.strip():
        raise ValueError("filename must be a non-empty string.")
    if max_chars < 1 or max_chars > 2000:
        raise ValueError("max_chars must be between 1 and 2000.")

    root = DOCS_ROOT.resolve()
    candidate = (root / filename.strip()).resolve()

    if not candidate.is_relative_to(root):
        raise ValueError(f"Access denied: '{filename}' escapes the allowed docs directory.")
    if not candidate.is_file():
        raise FileNotFoundError(f"Documentation file not found: '{filename}'")

    text = candidate.read_text(encoding="utf-8")
    if len(text) > max_chars:
        return text[:max_chars] + "..."
    return text
