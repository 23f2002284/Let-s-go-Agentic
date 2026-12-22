from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_02", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_rewoo_executes_dependent_placeholders_in_two_llm_calls():
    plan = mod.ReWOOPlan(
        steps=[
            mod.ReWOOStep(plan_thought="owner", var="#E1", tool_name="lookup_owner", tool_arg="checkout-api"),
            mod.ReWOOStep(plan_thought="slack", var="#E2", tool_name="lookup_oncall_slack", tool_arg="#E1"),
        ]
    )
    res = mod.execute_rewoo_plan(
        plan,
        mod.MOCK_TOOLS,
        lambda q, ev: f"Page {ev['#E2']} ({ev['#E1']})",
        "Who owns checkout-api?",
    )
    assert res["rewoo_llm_calls"] == 2
    assert res["equivalent_react_llm_calls"] == 3
    assert res["trace"][1]["resolved_arg"] == "Team Payments (Alice)"
    assert "#oncall-payments" in res["final_answer"]


def test_mast_taxonomy_catches_spec_misalignment_and_verification_failures():
    turns = [
        mod.AgentTurn(1, "A", "researcher", "read_logs", "Checked logs", verified=True),
        mod.AgentTurn(2, "B", "critic", "deploy_prod", "BLOCKER: unsafe flag", verified=True),
        mod.AgentTurn(3, "A", "researcher", "read_logs", "Duplicate log scan", verified=True),
        mod.AgentTurn(4, "C", "lead", "close", "Approved and done!", referenced_peers=[], verified=False),
    ]
    codes = {f.code for f in mod.diagnose_mast_failures(turns)}
    assert "FM-1.2" in codes  # duplicate tool call
    assert "FM-1.3" in codes  # critic called deploy
    assert "FM-2.1" in codes  # ignored active blocker
    assert "FM-3.1" in codes  # unverified approval


def test_scaling_law_prefers_single_agent_under_tight_coupling():
    tight = mod.recommend_agent_topology(subtasks=4, coupling_score=0.85)
    loose = mod.recommend_agent_topology(subtasks=4, coupling_score=0.15)
    assert tight["recommended"] == "single_agent"
    assert loose["recommended"] == "multi_agent"
    assert loose["multi_agent_wall_s"] < loose["single_agent_wall_s"]
