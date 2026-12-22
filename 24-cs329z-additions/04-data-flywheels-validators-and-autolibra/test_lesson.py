from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_04", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_four_tuple_audit_rejects_leaky_unbounded_task():
    bad = mod.FourTupleTask(
        "bad",
        "Solve it",
        pinned_env=False,
        network_isolated=False,
        wiped_git_history=False,
        max_turns=None,
        timeout_sec=None,
        verifier_type="exact_string_only",
        accepts_alternative_valid_solutions=False,
    )
    res_bad = mod.audit_four_tuple_task(bad)
    assert res_bad["passed_audit"] is False
    assert len(res_bad["issues"]) >= 5

    good = mod.FourTupleTask(
        "good",
        "Fix billing rounding mismatch in tax calculator so all outcome tests pass cleanly.",
        pinned_env=True,
        network_isolated=True,
        wiped_git_history=True,
        max_turns=15,
        timeout_sec=120,
        verifier_type="outcome_tests",
        accepts_alternative_valid_solutions=True,
    )
    assert mod.audit_four_tuple_task(good)["passed_audit"] is True


def test_criteria_drift_and_flywheel_promotion():
    records = [
        mod.TraceReviewRecord("t1", "q1", "out1", validator_pass=True, human_pass=False, human_critique="Missing SQL LIMIT and wrong CSV format"),
        mod.TraceReviewRecord("t2", "q2", "out2", validator_pass=True, human_pass=True, human_critique="Good"),
    ]
    align = mod.measure_validator_alignment(records)
    assert align["false_pass_count"] == 1
    assert align["criteria_drift_detected"] is True
    promoted = mod.promote_to_flywheel_dataset(records)
    assert len(promoted) == 1
    assert promoted[0]["validator_error"] == "FALSE_PASS"


def test_autolibra_induction_and_tiny_benchmark_estimate():
    metrics = mod.induce_autolibra_metrics(
        ["Query ran without LIMIT on prod table", "Output ignored requested CSV format and invented revenue number"]
    )
    names = {m.metric_name for m in metrics}
    assert {"bounded_query_guard", "requested_output_format", "evidence_grounded_claims"}.issubset(names)

    est = mod.tiny_benchmark_estimate({"a1": 0.5, "a2": 1.0}, {"a1": 0.6, "a2": 0.4})
    assert abs(est - 0.70) < 1e-6
