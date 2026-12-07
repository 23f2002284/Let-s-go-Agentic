from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "sre_runbooks_child_chunks"
EMBEDDING_MODEL = "models/gemini-embedding-001"
CHAT_MODEL = "gemini-2.5-flash"

# Synthetic SRE Runbook Corpus (Parent documents)
RUNBOOKS: dict[str, dict[str, str]] = {
    "RB-PG-904": {
        "title": "PostgreSQL Connection Pool Exhaustion (ERR_PG_POOL_904)",
        "body": (
            "Error Code: ERR_PG_POOL_904. Symptom: Checkout API returns 503 Service Unavailable "
            "after PgBouncer active client wait queue exceeds 250ms.\n"
            "Root Cause: Long-running analytical queries holding transaction-mode connections open "
            "or a leaked connection pool after an ORM worker reload.\n"
            "Immediate Mitigation Command:\n"
            "  psql -h prod-pgbouncer.internal -p 6432 pgbouncer -c 'SHOW POOLS;'\n"
            "  kubectl rollout restart deployment/checkout-api -n prod-core\n"
            "Escalation: Page @db-oncall if active_waiting > 50 after 3 minutes."
        ),
    },
    "RB-K8S-137": {
        "title": "Container Out-of-Memory Termination (K8S_OOM_137)",
        "body": (
            "Error Code: K8S_OOM_137. Symptom: Kubernetes batch worker pods disappear mid-job "
            "with exit code 137 (SIGKILL from Linux cgroup OOM killer) during memory spikes.\n"
            "Root Cause: Unbounded Pandas/Parquet buffering in memory exceeds the pod's 2Gi limit.\n"
            "Immediate Mitigation Command:\n"
            "  kubectl describe pod <pod-name> -n prod-batch | grep -A3 'Last State'\n"
            "  helm upgrade batch-worker ./charts/worker --set resources.limits.memory=4Gi\n"
            "Escalation: Switch job to streaming chunks if peak RSS still crosses 3.5Gi."
        ),
    },
    "RB-PULSE-429": {
        "title": "Gateway Burst Rate Limit Exceeded (PULSE_429_BURST)",
        "body": (
            "Error Code: PULSE_429_BURST. Symptom: Downstream webhook callers receive HTTP 429 "
            "with Retry-After: 12 header during morning digest fan-out.\n"
            "Root Cause: Token bucket burst ceiling (120 req/sec per tenant) saturated by unthrottled retries.\n"
            "Immediate Mitigation Command:\n"
            "  redis-cli -h edge-rl.internal GET 'rl:burst:tenant_override'\n"
            "  pulse-ctl quota set --tenant <id> --burst 300 --ttl 30m\n"
            "Escalation: Enable exponential backoff with full jitter in client SDK."
        ),
    },
    "RB-TLS-525": {
        "title": "Edge Origin SSL Handshake Failure (TLS_HANDSHAKE_525)",
        "body": (
            "Error Code: TLS_HANDSHAKE_525. Symptom: External users hit 525 errors immediately after "
            "edge certificate rotation or SNI ingress reload.\n"
            "Root Cause: Origin Nginx presents an expired intermediate CA chain or mismatches ALPN.\n"
            "Immediate Mitigation Command:\n"
            "  openssl s_client -connect origin-api.internal:443 -servername api.acme.io </dev/null\n"
            "  kubectl rollout undo deployment/edge-ingress -n prod-edge\n"
            "Escalation: Re-issue origin cert bundle via Vault PKI and verify fullchain.pem."
        ),
    },
    "RB-REDIS-301": {
        "title": "Redis Cluster Slot Migration Redirect (REDIS_MOVED_301)",
        "body": (
            "Error Code: REDIS_MOVED_301. Symptom: Session cache reads throw MOVED slot errors "
            "after adding a new shard to the Redis cluster.\n"
            "Root Cause: Legacy non-cluster client library ignores ASK/MOVED topology updates.\n"
            "Immediate Mitigation Command:\n"
            "  redis-cli -c -h cache-01.internal CLUSTER SLOTS\n"
            "  Feature-flag session-service to use cluster-aware RedisClusterClient.\n"
            "Escalation: Freeze shard resharding until all app replicas refresh cluster topology."
        ),
    },
    "RB-KAFKA-812": {
        "title": "Consumer Group Partition Lag Spike (KAFKA_LAG_812)",
        "body": (
            "Error Code: KAFKA_LAG_812. Symptom: Real-time billing ledger lags > 15 minutes behind "
            "Kafka topic offsets on partitions 4 and 7.\n"
            "Root Cause: Single slow partition key ('enterprise-mega-tenant') causes rebalance loops.\n"
            "Immediate Mitigation Command:\n"
            "  kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group billing-v2\n"
            "  Increase max.poll.interval.ms to 600000 and scale consumer replicas to partition count.\n"
            "Escalation: Route hot tenant events to dedicated priority topic."
        ),
    },
}


@dataclass
class FusedHit:
    """Tracks BM25 rank, Dense rank, combined RRF score, and parent_id."""

    chunk_id: str
    parent_id: str
    preview: str
    bm25_rank: int | None
    dense_rank: int | None
    rrf_score: float


def tokenize_code_aware(text: str) -> list[str]:
    """Tokenize preserving alphanumeric error codes with underscores (e.g., err_pg_pool_904)."""
    return re.findall(r"[A-Za-z0-9_]+", text.lower())


def build_parent_and_child_docs() -> tuple[dict[str, Document], list[Document], list[str]]:
    """Split each full parent runbook into small child chunks linked by parent_id."""
    parent_docs: dict[str, Document] = {}
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=190,
        chunk_overlap=30,
        separators=["\n", ". ", " ", ""],
    )

    child_docs: list[Document] = []
    child_ids: list[str] = []

    for parent_id, entry in RUNBOOKS.items():
        full_text = f"[{parent_id}] {entry['title']}\n{entry['body']}"
        parent_doc = Document(
            page_content=full_text,
            metadata={"parent_id": parent_id, "title": entry["title"]},
        )
        parent_docs[parent_id] = parent_doc

        pieces = splitter.split_text(full_text)
        for idx, piece in enumerate(pieces):
            cid = f"{parent_id}::c{idx}"
            child_docs.append(
                Document(
                    page_content=piece,
                    metadata={
                        "chunk_id": cid,
                        "parent_id": parent_id,
                        "title": entry["title"],
                    },
                )
            )
            child_ids.append(cid)

    return parent_docs, child_docs, child_ids


def build_indexes(
    child_docs: list[Document],
    child_ids: list[str],
    api_key: str,
) -> tuple[BM25Okapi, Chroma]:
    """Build in-memory BM25 index and local ChromaDB dense vector index."""
    tokenized_corpus = [tokenize_code_aware(doc.page_content) for doc in child_docs]
    bm25 = BM25Okapi(tokenized_corpus)

    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key,
    )
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    vector_store.add_documents(documents=child_docs, ids=child_ids)
    return bm25, vector_store


def reciprocal_rank_fusion(
    query: str,
    child_docs: list[Document],
    bm25: BM25Okapi,
    vector_store: Chroma,
    top_n: int = 8,
    rrf_k: int = 60,
) -> list[FusedHit]:
    """Fuse BM25 lexical ranks and Dense vector ranks via Reciprocal Rank Fusion."""
    # 1. BM25 lexical ranking
    q_tokens = tokenize_code_aware(query)
    bm25_scores = bm25.get_scores(q_tokens)
    bm25_order = sorted(
        range(len(child_docs)),
        key=lambda i: bm25_scores[i],
        reverse=True,
    )[:top_n]
    bm25_ranks: dict[str, int] = {}
    for rank, idx in enumerate(bm25_order, start=1):
        if bm25_scores[idx] > 0:
            cid = child_docs[idx].metadata["chunk_id"]
            bm25_ranks[cid] = rank

    # 2. Dense vector ranking
    dense_results = vector_store.similarity_search_with_score(query, k=top_n)
    dense_ranks: dict[str, int] = {}
    doc_by_cid: dict[str, Document] = {d.metadata["chunk_id"]: d for d in child_docs}
    for rank, (doc, _dist) in enumerate(dense_results, start=1):
        cid = doc.metadata["chunk_id"]
        dense_ranks[cid] = rank

    # 3. Fuse via RRF: score(d) = sum(1 / (k + rank_i(d)))
    candidate_ids = set(bm25_ranks) | set(dense_ranks)
    fused: list[FusedHit] = []
    for cid in candidate_ids:
        b_rank = bm25_ranks.get(cid)
        d_rank = dense_ranks.get(cid)
        score = 0.0
        if b_rank is not None:
            score += 1.0 / (rrf_k + b_rank)
        if d_rank is not None:
            score += 1.0 / (rrf_k + d_rank)
        doc = doc_by_cid[cid]
        fused.append(
            FusedHit(
                chunk_id=cid,
                parent_id=doc.metadata["parent_id"],
                preview=doc.page_content.replace("\n", " ")[:75],
                bm25_rank=b_rank,
                dense_rank=d_rank,
                rrf_score=score,
            )
        )

    fused.sort(key=lambda h: h.rrf_score, reverse=True)
    return fused


def expand_to_parents(
    fused_hits: list[FusedHit],
    parent_docs: dict[str, Document],
    max_parents: int = 2,
) -> list[Document]:
    """Deduplicate winning child hits and return their complete parent runbooks."""
    seen: set[str] = set()
    parents: list[Document] = []
    for hit in fused_hits:
        if hit.parent_id in seen:
            continue
        seen.add(hit.parent_id)
        parents.append(parent_docs[hit.parent_id])
        if len(parents) >= max_parents:
            break
    return parents


def answer_query(query: str, parents: list[Document], llm: ChatGoogleGenerativeAI) -> str:
    """Answer strictly from the expanded parent runbooks."""
    context = "\n\n---\n\n".join(doc.page_content for doc in parents)
    resp = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are an SRE incident assistant. Answer concisely using ONLY the retrieved "
                    "runbooks below. Always include the exact runbook ID in brackets (e.g. [RB-PG-904]) "
                    "and quote any exact mitigation command."
                )
            ),
            HumanMessage(content=f"Runbooks:\n{context}\n\nIncident Question: {query}"),
        ]
    )
    if isinstance(resp.content, list):
        parts = [
            block.get("text", "")
            for block in resp.content
            if isinstance(block, dict) and block.get("type") == "text"
        ]
        return "\n".join(parts).strip()
    return str(resp.content)


def main() -> None:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    parent_docs, child_docs, child_ids = build_parent_and_child_docs()
    print("=== Lesson 05-04: Hybrid BM25 + Dense Vector + RRF + Parent-Child RAG ===")
    print(f"Indexed {len(parent_docs)} parent runbooks -> {len(child_docs)} child chunks.\n")

    bm25, vector_store = build_indexes(child_docs, child_ids, api_key)
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key)

    queries = [
        (
            "Exact Error-Code Query",
            "What causes ERR_PG_POOL_904 and what is the immediate mitigation command?",
        ),
        (
            "Semantic Paraphrase Query (no error code)",
            "Batch job containers keep getting killed silently when memory spikes past the limit.",
        ),
        (
            "Mixed Code + Symptom Query",
            "Users hit TLS_HANDSHAKE_525 right after rotating edge certificates. How do we roll back?",
        ),
    ]

    for label, query in queries:
        print("=" * 72)
        print(f"[{label}] {query}")
        fused = reciprocal_rank_fusion(query, child_docs, bm25, vector_store)

        print("Top-4 Child Hits (BM25 rank | Dense rank | RRF score):")
        for hit in fused[:4]:
            b_str = f"#{hit.bm25_rank}" if hit.bm25_rank else "-"
            d_str = f"#{hit.dense_rank}" if hit.dense_rank else "-"
            print(
                f"  - {hit.chunk_id:<16} | BM25={b_str:<3} Dense={d_str:<3} "
                f"RRF={hit.rrf_score:.4f} | {hit.preview}..."
            )

        parents = expand_to_parents(fused, parent_docs, max_parents=2)
        print(f"Expanded to {len(parents)} full parent runbooks: {[p.metadata['parent_id'] for p in parents]}")
        answer = answer_query(query, parents, llm)
        print(f"\nAnswer:\n{answer}\n")


if __name__ == "__main__":
    main()
