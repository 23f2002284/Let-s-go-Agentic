# WHY THIS FILE EXISTS:
# Phase 6.4.2 — ChromaDB-Backed Semantic Cache.
# Caches (query, response) pairs by embedding similarity so paraphrased repeat
# questions hit the cache in milliseconds at $0 LLM cost, while distinct topics
# miss the distance threshold and hit Gemini normally.

from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

CHAT_MODEL = "gemini-2.5-flash"
EMBED_MODEL = "models/gemini-embedding-001"
CACHE_DIR = Path(__file__).resolve().parent / "chroma_db"
COLLECTION_NAME = "semantic_llm_cache"
MAX_CACHE_DISTANCE = 0.16  # Strict L2 threshold so only true paraphrases hit


class SemanticCache:
    """Vector-backed semantic cache with strict distance cutoff."""

    def __init__(self, api_key: str, max_distance: float = MAX_CACHE_DISTANCE) -> None:
        self.max_distance = max_distance
        embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL, google_api_key=api_key)
        self.store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(CACHE_DIR),
        )

    def lookup(self, query: str) -> tuple[str | None, float | None]:
        if self.store._collection.count() == 0:
            return None, None
        hits = self.store.similarity_search_with_score(query, k=1)
        if not hits:
            return None, None
        doc, distance = hits[0]
        if distance <= self.max_distance:
            return str(doc.metadata["answer"]), float(distance)
        return None, float(distance)

    def put(self, query: str, answer: str) -> None:
        doc_id = hashlib.sha256(query.strip().lower().encode("utf-8")).hexdigest()[:16]
        self.store.add_documents(
            documents=[Document(page_content=query, metadata={"answer": answer})],
            ids=[doc_id],
        )


def query_with_cache(
    cache: SemanticCache,
    llm: ChatGoogleGenerativeAI,
    query: str,
) -> dict:
    """Serve from semantic cache on close match, or call Gemini and cache the answer."""
    t0 = time.perf_counter()
    cached_ans, best_dist = cache.lookup(query)
    if cached_ans is not None:
        return {
            "hit": True,
            "distance": best_dist,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
            "answer": cached_ans,
        }

    resp = llm.invoke(
        [
            SystemMessage(content="Answer concisely in 1-2 sentences."),
            HumanMessage(content=query),
        ]
    )
    answer = str(resp.content).strip()
    cache.put(query, answer)
    return {
        "hit": False,
        "distance": best_dist,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
        "answer": answer,
    }


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    # Reset collection cleanly so demo always demonstrates Cold Miss -> Paraphrase Hit -> Topic Miss.
    cache = SemanticCache(api_key=api_key, max_distance=MAX_CACHE_DISTANCE)
    existing = cache.store.get()["ids"]
    if existing:
        cache.store.delete(ids=existing)

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)

    queries = [
        ("1. Cold Query (Expect MISS)", "What does HTTP 429 Too Many Requests mean?"),
        ("2. Paraphrase (Expect HIT @ $0)", "What is the meaning of an HTTP 429 Too Many Requests status?"),
        ("3. Different Topic (Expect MISS)", "What does HTTP 401 Unauthorized mean?"),
    ]

    print("=== Phase 6.4.2: Semantic Cache Demo ===")
    outcomes = []
    for label, q in queries:
        res = query_with_cache(cache, llm, q)
        outcomes.append(res)
        status = "CACHE HIT ($0 LLM)" if res["hit"] else "CACHE MISS (LLM called)"
        dist_str = f"{res['distance']:.4f}" if res["distance"] is not None else "n/a"
        print(f"\n{label}: {status} | dist={dist_str} | time={res['latency_ms']}ms")
        print(f"  Q: {q}")
        print(f"  A: {res['answer']}")

    assert outcomes[0]["hit"] is False
    assert outcomes[1]["hit"] is True
    assert outcomes[2]["hit"] is False
    print("\nSemantic cache verification PASSED: Miss -> Paraphrase Hit -> Distinct Miss.")


if __name__ == "__main__":
    main()
