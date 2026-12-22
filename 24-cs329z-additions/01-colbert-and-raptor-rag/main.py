"""
Module 24-01 (Stanford CS329Z Lecture 03 — RAG):
ColBERT Late Interaction (MaxSim) & RAPTOR Recursive Abstractive Tree Indexing.

Demonstrates two core upgrades over single-vector flat chunk RAG:
  Part A: Why single-vector bi-encoder (DPR-style mean pooling) loses rare multi-aspect
          matches while ColBERT token-level MaxSim preserves crisp match signals without
          requiring expensive cross-encoder query-time recomputation.
  Part B: Why flat top-k leaf chunks miss global "whole-corpus" synthesis queries, and how
          RAPTOR recursive clustering + summarization enables collapsed-tree retrieval across
          both leaf details (Level 0) and high-level abstractions (Level 1+).
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from utils.response_utils import fetch_response_text  # noqa: E402

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

# Compact synonym groups to model semantic token similarity deterministically alongside lexical stems.
SYNONYM_CONCEPTS: dict[str, str] = {
    "rotate": "concept_rotate",
    "rotation": "concept_rotate",
    "refresh": "concept_rotate",
    "crash": "concept_oom",
    "oom": "concept_oom",
    "memory": "concept_oom",
    "evict": "concept_oom",
    "token": "concept_auth",
    "pkce": "concept_auth",
    "oauth": "concept_auth",
    "auth": "concept_auth",
    "deploy": "concept_rollout",
    "rollout": "concept_rollout",
    "release": "concept_rollout",
    "latency": "concept_perf",
    "slow": "concept_perf",
    "timeout": "concept_perf",
    "guard": "concept_safety",
    "audit": "concept_safety",
    "approval": "concept_safety",
}

STOPWORDS = {
    "the", "and", "or", "is", "are", "for", "of", "to", "in", "on", "a", "an",
    "with", "when", "what", "how", "all", "that", "this", "by", "from", "at",
}


# ---------------------------------------------------------------------------
# Pure Deterministic ColBERT & Bi-Encoder Retrieval Primitives
# ---------------------------------------------------------------------------


def tokenize_terms(text: str) -> list[str]:
    """Extract normalized non-stopword content tokens while preserving error codes/flags."""
    raw = re.findall(r"[a-zA-Z0-9_.\-]+", text.lower())
    return [t.strip(".-_") for t in raw if t.strip(".-_") and t not in STOPWORDS]


def _hash_unit_vector(key: str, dim: int) -> np.ndarray:
    """Deterministic unit-norm projection vector for a token or semantic concept key."""
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "big")
    rng = np.random.default_rng(seed)
    vec = rng.standard_normal(dim)
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 0 else vec


def token_embeddings_matrix(text: str, dim: int = 64) -> np.ndarray:
    """
    Build L2-normalized token embedding rows [num_tokens, dim].
    Blends exact lexical stem identity with mapped semantic concept identity so
    multi-token matches don't wash out rare codes like 'PKCE' or 'OOM'.
    """
    terms = tokenize_terms(text)
    if not terms:
        return np.zeros((1, dim), dtype=np.float32)

    rows: list[np.ndarray] = []
    for term in terms:
        vec = _hash_unit_vector(f"lex:{term}", dim) * 0.70
        concept = SYNONYM_CONCEPTS.get(term)
        if concept:
            vec = vec + _hash_unit_vector(f"sem:{concept}", dim) * 0.65
        norm = float(np.linalg.norm(vec))
        rows.append((vec / norm) if norm > 0 else vec)
    return np.vstack(rows)


def bi_encoder_score(query: str, doc: str, dim: int = 64) -> float:
    """
    DPR-style single-vector cosine similarity after mean-pooling every token
    in the query and document into a single dense vector.
    """
    q_mat = token_embeddings_matrix(query, dim=dim)
    d_mat = token_embeddings_matrix(doc, dim=dim)
    q_vec = q_mat.mean(axis=0)
    d_vec = d_mat.mean(axis=0)
    q_norm = float(np.linalg.norm(q_vec))
    d_norm = float(np.linalg.norm(d_vec))
    if q_norm == 0.0 or d_norm == 0.0:
        return 0.0
    return float(np.dot(q_vec, d_vec) / (q_norm * d_norm))


def colbert_maxsim_score(query: str, doc: str, dim: int = 64) -> float:
    """
    ColBERT Late Interaction:
      MaxSim(Q, D) = sum_i max_j (q_i . d_j)
    Each query token independently locates its strongest matching document token
    before summing, preventing long background paragraphs from diluting rare phrases.
    """
    q_mat = token_embeddings_matrix(query, dim=dim)
    d_mat = token_embeddings_matrix(doc, dim=dim)
    # Pairwise cosine matrix [|Q|, |D|] (rows are already L2-normalized)
    sim_matrix = q_mat @ d_mat.T
    per_query_max = sim_matrix.max(axis=1)
    return float(per_query_max.sum())


# ---------------------------------------------------------------------------
# RAPTOR Hierarchical Abstractive Tree Indexing Primitives
# ---------------------------------------------------------------------------


@dataclass
class RaptorNode:
    node_id: str
    level: int
    text: str
    children_ids: list[str] = field(default_factory=list)
    title: str = ""


def build_raptor_tree(
    leaf_chunks: list[dict[str, str]],
    summarizer_fn: Callable[[list[RaptorNode], int], str],
    group_size: int = 3,
) -> list[RaptorNode]:
    """
    Build a bottom-up RAPTOR tree:
      Level 0 = raw document chunks
      Level k = cluster summaries combining up to `group_size` nodes from Level k-1
    Stops once a level reaches a single root synthesis node.
    """
    if not leaf_chunks:
        raise ValueError("leaf_chunks must not be empty.")
    if group_size < 2:
        raise ValueError("group_size must be at least 2 so levels converge.")

    all_nodes: list[RaptorNode] = []
    current_level_nodes: list[RaptorNode] = []
    for idx, ch in enumerate(leaf_chunks):
        node = RaptorNode(
            node_id=ch.get("id", f"L0-{idx}"),
            level=0,
            title=ch.get("title", f"Chunk {idx}"),
            text=ch["text"],
        )
        all_nodes.append(node)
        current_level_nodes.append(node)

    level = 1
    while len(current_level_nodes) > 1:
        next_level_nodes: list[RaptorNode] = []
        for g_idx in range(0, len(current_level_nodes), group_size):
            group = current_level_nodes[g_idx : g_idx + group_size]
            if len(group) == 1 and level > 1:
                next_level_nodes.append(group[0])
                continue
            summary_text = summarizer_fn(group, level)
            parent = RaptorNode(
                node_id=f"L{level}-{g_idx // group_size}",
                level=level,
                title=f"Summary L{level} ({', '.join(n.node_id for n in group)})",
                text=summary_text.strip(),
                children_ids=[n.node_id for n in group],
            )
            all_nodes.append(parent)
            next_level_nodes.append(parent)
        current_level_nodes = next_level_nodes
        level += 1

    return all_nodes


def collapsed_tree_search(
    query: str,
    nodes: list[RaptorNode],
    score_fn: Callable[[str, str], float] | None = None,
    top_k: int = 3,
    min_level: int | None = None,
    max_level: int | None = None,
) -> list[tuple[RaptorNode, float]]:
    """
    Search across ALL tree levels together (collapsed RAPTOR tree) or within level bounds.
    Detail queries naturally hit Level 0 chunks; high-level overview queries hit Level 1+ summaries.
    """
    scorer = score_fn or (lambda q, t: colbert_maxsim_score(q, t))
    filtered = [
        n
        for n in nodes
        if (min_level is None or n.level >= min_level)
        and (max_level is None or n.level <= max_level)
    ]
    scored = [(node, scorer(query, node.text)) for node in filtered]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


# ---------------------------------------------------------------------------
# Sample Corpus + Live Gemini Run
# ---------------------------------------------------------------------------

CORPUS_CHUNKS = [
    {
        "id": "doc-auth-oom",
        "title": "Edge Gateway PKCE & OOM Incident Spec",
        "text": (
            "During normal traffic the edge gateway handles static asset routing, TLS termination, "
            "header forwarding, gzip compression, health probes, and geo-IP tagging across 40 regions. "
            "Rule 4B: whenever worker memory spikes trigger OOM eviction (--max-oom-retries=4), "
            "rotate the OAuth PKCE code_verifier immediately so replayed sessions cannot reuse stale tokens."
        ),
    },
    {
        "id": "doc-pkce-ui",
        "title": "Mobile Client PKCE Login Walkthrough",
        "text": (
            "Mobile apps open an in-app browser using OAuth PKCE S256 challenges, redirect back to "
            "myapp://callback, and refresh OAuth access tokens every 15 minutes cleanly for user login UX."
        ),
    },
    {
        "id": "doc-oom-kernel",
        "title": "Batch ETL JVM OOM Tuning Notes",
        "text": (
            "Nightly Spark ETL workers experience occasional JVM OOM heap errors during CSV joins. "
            "Increase executor memory overhead and adjust cgroup swap flags before restarting batch jobs."
        ),
    },
    {
        "id": "doc-rollout-p1",
        "title": "Rollout Phase 1: Canary & Schema Shadowing",
        "text": (
            "Phase 1 rollout deploys read-only shadow traffic to 2% of canary pods, verifying latency "
            "remains below 120ms and zero schema validation mismatches occur before approving stage 2."
        ),
    },
    {
        "id": "doc-rollout-p2",
        "title": "Rollout Phase 2: Blast-Radius Isolation Gate",
        "text": (
            "Phase 2 enables regional tenant isolation, automated error-budget freeze on >0.5% HTTP 5xx, "
            "and mandatory human audit sign-off for any config mutation affecting payment tables."
        ),
    },
    {
        "id": "doc-rollout-p3",
        "title": "Rollout Phase 3: Global Cutover & Rollback SLA",
        "text": (
            "Phase 3 shifts 100% production traffic across EU/US clusters while preserving instant 60-second "
            "blue-green rollback pointers and continuous cost telemetry export."
        ),
    },
]


def _make_gemini_summarizer() -> Callable[[list[RaptorNode], int], str]:
    """Use Gemini 2.5 Flash to summarize clustered RAPTOR nodes when API key exists."""
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, temperature=0.0)

    def summarize(group: list[RaptorNode], level: int) -> str:
        joined = "\n\n".join(f"[{n.node_id} - {n.title}]: {n.text}" for n in group)
        resp = llm.invoke(
            [
                SystemMessage(
                    content=(
                        "You build a high-level thematic RAPTOR parent summary (2-3 conceptual sentences). "
                        "Capture overarching goals, stages, and risk themes across child nodes, abstracting "
                        "away low-level CLI flags, exact config literals, and code variable identifiers."
                    )
                ),
                HumanMessage(content=f"Summarize Level {level} cluster:\n\n{joined}"),
            ]
        )
        return fetch_response_text(resp)

    return summarize


def _extractive_fallback_summarizer(group: list[RaptorNode], level: int) -> str:
    """Offline fallback summarizer if GEMINI_API_KEY is unset."""
    return f"[L{level} Cluster Synthesis] " + " | ".join(f"{n.title}: {n.text}" for n in group)


def run_demo() -> None:
    print("=== Module 24-01: ColBERT MaxSim & RAPTOR Hierarchical RAG ===\n")

    # Part A: Rare multi-aspect query diluted by long background paragraph in single-vector DPR
    query = "OAuth PKCE rotation when OOM happens"
    bi_ranked = sorted(
        [(ch["id"], bi_encoder_score(query, ch["text"])) for ch in CORPUS_CHUNKS],
        key=lambda x: x[1],
        reverse=True,
    )
    col_ranked = sorted(
        [(ch["id"], colbert_maxsim_score(query, ch["text"])) for ch in CORPUS_CHUNKS],
        key=lambda x: x[1],
        reverse=True,
    )

    print(f"Part A Query: {query!r}")
    print("  Target needle chunk: 'doc-auth-oom' (PKCE rule buried inside 40-region boilerplate)")
    print("  Bi-Encoder (Mean-Pooled DPR) Top-3:", [(cid, round(s, 3)) for cid, s in bi_ranked[:3]])
    print("  ColBERT (Late-Interaction MaxSim) Top-3:", [(cid, round(s, 3)) for cid, s in col_ranked[:3]])

    # Part B: Build RAPTOR Tree and compare flat leaf retrieval vs collapsed tree retrieval
    has_key = bool(os.getenv("GEMINI_API_KEY"))
    summarizer = _make_gemini_summarizer() if has_key else _extractive_fallback_summarizer
    print(f"\nPart B: Building RAPTOR Tree ({'live Gemini 2.5 Flash' if has_key else 'extractive fallback'})...")
    nodes = build_raptor_tree(CORPUS_CHUNKS, summarizer_fn=summarizer, group_size=3)
    for lvl in sorted({n.level for n in nodes}):
        lvl_nodes = [n for n in nodes if n.level == lvl]
        print(f"  Level {lvl}: {len(lvl_nodes)} node(s) -> {[n.node_id for n in lvl_nodes]}")

    overview_query = "Summarize all three rollout phases including canary traffic, blast-radius isolation, and rollback SLA"
    flat_top2 = collapsed_tree_search(overview_query, nodes, top_k=2, max_level=0)
    raptor_top2 = collapsed_tree_search(overview_query, nodes, top_k=2)

    print(f"\nOverview Query: {overview_query!r}")
    print("  Flat Leaf-Only Top-2 (can miss Phase 3/overall arc):", [(n.node_id, round(s, 3)) for n, s in flat_top2])
    print("  RAPTOR Collapsed-Tree Top-2 (surfaces cluster/root synthesis!):", [(n.node_id, f"L{n.level}", round(s, 3)) for n, s in raptor_top2])

    needle_query = "Rule 4B exact flag --max-oom-retries=4 rotate PKCE code_verifier on worker OOM eviction"
    needle_top1 = collapsed_tree_search(needle_query, nodes, top_k=1)
    print(f"\nPinpoint Query: {needle_query!r}")
    print("  RAPTOR Collapsed-Tree Top-1 (drops back to exact Level 0 chunk):", [(n.node_id, f"L{n.level}", round(s, 3)) for n, s in needle_top1])


if __name__ == "__main__":
    run_demo()
