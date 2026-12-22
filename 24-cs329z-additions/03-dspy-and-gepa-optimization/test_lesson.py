from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import dspy
from dspy.utils.dummies import DummyLM

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_03", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_dspy_module_and_bootstrap_compile_offline_with_dummylm():
    # DSPy 3.5+ ChainOfThought prepends output field `plan` alongside Signature outputs
    answers = {
        ex.ticket: {"plan": "Deterministic mock reasoning.", "route": ex.route}
        for ex in (mod.TRAIN_EXAMPLES + mod.DEV_EXAMPLES)
    }
    dummy = DummyLM(answers)
    with dspy.context(lm=dummy):
        program = mod.IncidentTriageModule()
        pred = program(ticket=mod.DEV_EXAMPLES[0].ticket)
        assert mod.normalize_route(pred.route) == mod.DEV_EXAMPLES[0].route

        compiler = dspy.BootstrapFewShot(
            metric=mod.triage_accuracy_metric,
            max_bootstrapped_demos=2,
            max_labeled_demos=2,
        )
        compiled = compiler.compile(mod.IncidentTriageModule(), trainset=mod.TRAIN_EXAMPLES[:3])
        assert mod.evaluate_module(compiled, mod.DEV_EXAMPLES) == 1.0


def test_gepa_feedback_metric_emits_score_and_actionable_text():
    gold = dspy.Example(ticket="AWS secret pushed in public log", route="SECURITY_ESCALATE").with_inputs("ticket")
    wrong_pred = dspy.Prediction(route="DOC_QUESTION")
    res = mod.triage_gepa_feedback_metric(gold, wrong_pred)
    assert res.score == 0.0
    assert "SECURITY_ESCALATE" in res.feedback

    right_pred = dspy.Prediction(route="SECURITY_ESCALATE")
    ok_res = mod.triage_gepa_feedback_metric(gold, right_pred)
    assert ok_res.score == 1.0


def test_pareto_frontier_select_prunes_dominated_candidates():
    pool = [
        mod.PromptCandidate("cheap-weak", "short", accuracy=0.60, prompt_tokens=20),
        mod.PromptCandidate("dominated", "bloated", accuracy=0.75, prompt_tokens=800),
        mod.PromptCandidate("gepa-best", "crisp", accuracy=0.95, prompt_tokens=150),
    ]
    frontier = mod.pareto_frontier_select(pool)
    names = [c.name for c in frontier]
    assert "gepa-best" in names
    assert "cheap-weak" in names
    assert "dominated" not in names
