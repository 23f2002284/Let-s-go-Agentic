# WHY THIS FILE EXISTS:
# Phase 5.2.1 — Deterministic pytest suite for agent tools.
# Verifies LLM-facing schemas/docstrings, billing math, mocked API lookups,
# path-traversal defenses, and fail-loud validation with 0 LLM calls.

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Allow running pytest from repo root or inside 06-evaluation/01-unit-testing-tools/
THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import tools  # noqa: E402
from tools import calculate_overage_cost, lookup_workspace_plan, read_doc_snippet  # noqa: E402


# --- 1. LLM Schema & Docstring Contracts ---


@pytest.mark.parametrize(
    "agent_tool,expected_args",
    [
        (calculate_overage_cost, {"events_used", "plan_limit", "rate_per_event"}),
        (lookup_workspace_plan, {"workspace_id"}),
        (read_doc_snippet, {"filename", "max_chars"}),
    ],
)
def test_tool_schema_and_docstring_contract(agent_tool, expected_args):
    """Every tool must expose a clear description and exact expected argument schema."""
    assert agent_tool.description and len(agent_tool.description.strip()) > 20
    schema_fields = set(agent_tool.args_schema.model_fields.keys())
    assert schema_fields == expected_args


# --- 2. calculate_overage_cost (Pure Deterministic Math) ---


def test_overage_cost_within_quota_is_zero():
    result = calculate_overage_cost.invoke({"events_used": 100_000, "plan_limit": 250_000})
    assert result == {"overage_events": 0, "overage_cost_usd": 0.0}


def test_overage_cost_exact_boundary_is_zero():
    result = calculate_overage_cost.invoke({"events_used": 250_000, "plan_limit": 250_000})
    assert result == {"overage_events": 0, "overage_cost_usd": 0.0}


def test_overage_cost_above_quota():
    result = calculate_overage_cost.invoke(
        {"events_used": 310_000, "plan_limit": 250_000, "rate_per_event": 0.002}
    )
    assert result == {"overage_events": 60_000, "overage_cost_usd": 120.0}


@pytest.mark.parametrize(
    "bad_input",
    [
        {"events_used": -1, "plan_limit": 100},
        {"events_used": 100, "plan_limit": -5},
        {"events_used": 100, "plan_limit": 50, "rate_per_event": -0.01},
    ],
)
def test_overage_cost_rejects_negative_values(bad_input):
    with pytest.raises(ValueError, match="must be >= 0"):
        calculate_overage_cost.invoke(bad_input)


# --- 3. lookup_workspace_plan (Mocked External API Seam) ---


def test_lookup_workspace_plan_happy_path(monkeypatch):
    def fake_fetch(workspace_id: str) -> dict:
        return {"plan": "Pro", "monthly_limit": 2_000_000, "status": "active"}

    monkeypatch.setattr(tools, "_fetch_workspace_record", fake_fetch)

    output = lookup_workspace_plan.invoke({"workspace_id": "  ws_alpha99  "})
    assert "Workspace ws_alpha99" in output
    assert "plan=Pro" in output
    assert "2000000" in output


def test_lookup_workspace_plan_not_found(monkeypatch):
    monkeypatch.setattr(tools, "_fetch_workspace_record", lambda _ws_id: None)

    with pytest.raises(LookupError, match="was not found"):
        lookup_workspace_plan.invoke({"workspace_id": "ws_missing"})


@pytest.mark.parametrize("bad_id", ["", "12345", "ws_", "ws_1"])
def test_lookup_workspace_plan_rejects_invalid_id(bad_id):
    with pytest.raises(ValueError, match="Invalid workspace_id"):
        lookup_workspace_plan.invoke({"workspace_id": bad_id})


# --- 4. read_doc_snippet (Isolated Filesystem + Path Traversal Defense) ---


def test_read_doc_snippet_truncates_cleanly(tmp_path, monkeypatch):
    sample = tmp_path / "guide.txt"
    sample.write_text("A" * 50, encoding="utf-8")
    monkeypatch.setattr(tools, "DOCS_ROOT", tmp_path)

    snippet = read_doc_snippet.invoke({"filename": "guide.txt", "max_chars": 20})
    assert snippet == ("A" * 20) + "..."


def test_read_doc_snippet_blocks_path_traversal(tmp_path, monkeypatch):
    secret = tmp_path.parent / "secret.txt"
    secret.write_text("TOP_SECRET", encoding="utf-8")
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    monkeypatch.setattr(tools, "DOCS_ROOT", docs_dir)

    with pytest.raises(ValueError, match="Access denied"):
        read_doc_snippet.invoke({"filename": "../secret.txt"})


def test_read_doc_snippet_missing_file_fails_loud(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "DOCS_ROOT", tmp_path)

    with pytest.raises(FileNotFoundError, match="not found"):
        read_doc_snippet.invoke({"filename": "does_not_exist.txt"})


@pytest.mark.parametrize("bad_chars", [0, -10, 5000])
def test_read_doc_snippet_rejects_out_of_range_max_chars(bad_chars):
    with pytest.raises(ValueError, match="max_chars"):
        read_doc_snippet.invoke({"filename": "guide.txt", "max_chars": bad_chars})
