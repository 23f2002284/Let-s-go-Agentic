from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_05", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_contextual_integrity_catches_recipient_leak_that_regex_misses():
    # Zero SSN/email/phone strings -> naive regex PII filter allows it!
    text = "Maya will miss standup because of her oncology appointment."
    assert mod.naive_regex_pii_allows(text) is True

    bad_flow = mod.PrivacyFlow(
        subject="employee:maya",
        sender="assistant:bot",
        recipient="channel:#general-chat",
        attribute="medical_leave_detail",
        transmission_principle="explicit_user_consent",
        outbound_text=text,
    )
    verdict_bad = mod.evaluate_contextual_integrity(bad_flow)
    assert verdict_bad["allowed"] is False
    assert verdict_bad["violation_type"] == "CI_RECIPIENT_VIOLATION"

    good_flow = mod.PrivacyFlow(
        subject="employee:maya",
        sender="assistant:bot",
        recipient="system:hr_leave_portal",
        attribute="medical_leave_detail",
        transmission_principle="explicit_user_consent",
        outbound_text=text,
    )
    assert mod.evaluate_contextual_integrity(good_flow)["allowed"] is True


def test_linkage_risk_blocks_unique_quasi_identifier_combination():
    pop = [
        {"city": "Zurich", "grad_year": "2019", "squad": "Billing"},
        {"city": "Zurich", "grad_year": "2019", "squad": "Search"},
        {"city": "London", "grad_year": "2021", "squad": "Billing"},
    ]
    safe = mod.detect_linkage_risk({"city": "Zurich", "grad_year": "2019"}, pop, min_k_anonymity=2)
    assert safe["blocked"] is False

    unsafe = mod.detect_linkage_risk({"city": "Zurich", "grad_year": "2019", "squad": "Billing"}, pop, min_k_anonymity=2)
    assert unsafe["matching_cohort_size"] == 1
    assert unsafe["deanonymization_risk"] is True
    assert unsafe["blocked"] is True
