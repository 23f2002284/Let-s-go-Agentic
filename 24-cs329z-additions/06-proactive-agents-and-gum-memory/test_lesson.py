from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_06", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_memory_stream_retrieves_by_recency_importance_relevance_and_reflects():
    ms = mod.MemoryStream(reflection_threshold=15.0)
    ms.add_observation("old-trivial", 1, "Fixed typo in footer.", importance=2.0)
    ms.add_observation("recent-key", 10, "Postgres schema migration failed lock timeout.", importance=9.0)

    top = ms.retrieve(current_step=11, query="Postgres schema lock timeout", top_k=1)
    assert top[0][0].mem_id == "recent-key"

    # Trigger reflection once threshold crossed (2 + 9 = 11 < 15 -> None; +5 = 16 >= 15 -> Reflection)
    assert ms.maybe_reflect(11, lambda obs: "Unused") is None
    ms.add_observation("backup", 12, "Always run staging snapshot before migration.", importance=5.0)
    refl = ms.maybe_reflect(12, lambda obs: f"Synthesized {len(obs)} migration rules.")
    assert refl is not None
    assert refl.kind == "reflection"


def test_memgpt_pager_evicts_and_pages_back_from_archival():
    pager = mod.MemGPTContextPager(max_working_items=2)
    pager.push_working("DB root token rotates at midnight UTC.")
    pager.push_working("Coffee chat scheduled at 3pm.")
    pager.push_working("PR #44 styling tweaked.")

    assert len(pager.working) == 2
    assert len(pager.archival) == 1
    found = pager.archival_search_and_page_in("DB token midnight")
    assert found == "DB root token rotates at midnight UTC."
    assert any("midnight UTC" in w for w in pager.working)


def test_proactive_horvitz_utility_and_bystander_guard():
    high = mod.UserHypothesis(hypothesis="Missing staging check", confidence=0.85, proposed_action="Offer check")
    assert mod.decide_proactive_intervention(high)["decision"] == "PROACTIVE_SUGGEST"

    mid = mod.UserHypothesis(hypothesis="Possible travel prep", confidence=0.40, proposed_action="Prefetch silently")
    assert mod.decide_proactive_intervention(mid)["decision"] == "BACKGROUND_PREP"

    bystander = mod.UserHypothesis(
        hypothesis="Read peer private DM on screen",
        confidence=0.95,
        proposed_action="Mention peer note",
        contains_bystander_data=True,
    )
    assert mod.decide_proactive_intervention(bystander)["decision"] == "SILENT_NOOP"
