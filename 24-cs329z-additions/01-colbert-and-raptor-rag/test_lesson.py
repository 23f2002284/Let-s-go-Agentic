from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

LESSON_PATH = Path(__file__).resolve().parent / "main.py"
SPEC = importlib.util.spec_from_file_location("lesson_24_01", LESSON_PATH)
assert SPEC and SPEC.loader
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_colbert_maxsim_outperforms_diluted_mean_pool_for_multi_aspect_needle():
    query = "OAuth PKCE rotation when OOM happens"
    # doc-auth-oom mixes long boilerplate + BOTH PKCE rotation AND OOM rules;
    # doc-pkce-ui talks tightly only about PKCE mobile login (higher mean-pool density!)
    assert mod.colbert_maxsim_score(query, mod.CORPUS_CHUNKS[0]["text"]) > mod.colbert_maxsim_score(
        query, mod.CORPUS_CHUNKS[1]["text"]
    )
    ranked_col = sorted(
        [(c["id"], mod.colbert_maxsim_score(query, c["text"])) for c in mod.CORPUS_CHUNKS],
        key=lambda x: x[1],
        reverse=True,
    )
    assert ranked_col[0][0] == "doc-auth-oom"


def test_build_raptor_tree_creates_multi_level_hierarchy():
    def fake_summarizer(group, level):
        return f"Synthesis L{level}: " + " ; ".join(n.title for n in group)

    nodes = mod.build_raptor_tree(mod.CORPUS_CHUNKS, summarizer_fn=fake_summarizer, group_size=3)
    levels = {n.level for n in nodes}
    # 6 leaves -> 2 L1 nodes -> 1 L2 root
    assert levels == {0, 1, 2}
    l2_roots = [n for n in nodes if n.level == 2]
    assert len(l2_roots) == 1
    assert len(l2_roots[0].children_ids) == 2


def test_collapsed_tree_search_picks_summary_for_overview_and_leaf_for_needle():
    def fake_summarizer(group, level):
        if any("Rollout" in n.title for n in group):
            return "Rollout phases overview: Phase 1 canary 2%, Phase 2 blast-radius isolation gate, Phase 3 global 60-second rollback SLA."
        return "Auth & ETL cluster: PKCE OOM mitigation and Spark memory tuning."

    nodes = mod.build_raptor_tree(mod.CORPUS_CHUNKS, summarizer_fn=fake_summarizer, group_size=3)
    overview = mod.collapsed_tree_search(
        "rollout phases canary isolation gate global rollback SLA", nodes, top_k=1
    )
    assert overview[0][0].level >= 1

    needle = mod.collapsed_tree_search("exact max-oom-retries=4 PKCE rule", nodes, top_k=1)
    assert needle[0][0].level == 0
    assert needle[0][0].node_id == "doc-auth-oom"
