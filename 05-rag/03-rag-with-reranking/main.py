# WHY THIS FILE EXISTS:
# Phase 5.1.3 — Two-Stage Retrieval (Bi-Encoder Recall + Cross-Encoder Reranking).
# Stage 1 fetches top-N=8 candidate chunks from ChromaDB quickly using embeddings.
# Stage 2 scores every (query, chunk) pair jointly with a CrossEncoder and keeps
# only the top-K=2 most relevant chunks for Gemini to answer from.

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from sentence_transformers import CrossEncoder

BASIC_RAG_DIR = Path(__file__).resolve().parent.parent / "01-basic-rag"
if str(BASIC_RAG_DIR) not in sys.path:
    sys.path.insert(0, str(BASIC_RAG_DIR))

from ingest import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, get_api_key  # noqa: E402

CHAT_MODEL = "gemini-2.5-flash"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

SYSTEM_PROMPT = """You are a strict documentation assistant for PulseAPI.
Answer the user's question ONLY using the reranked context chunks below.
Cite source filenames in square brackets (e.g., [webhooks.txt]).
If the context does not answer the question, reply:
"I don't have that information in the docs." """


@dataclass
class RankedChunk:
    """Tracks a chunk's Stage 1 (bi-encoder) vs. Stage 2 (cross-encoder) rank."""

    doc: Document
    bi_rank: int
    bi_distance: float
    rerank_score: float
    rerank_rank: int = 0


def load_vector_store(api_key: str) -> Chroma:
    """Load the persisted ChromaDB store from 01-basic-rag, failing loudly if missing."""
    if not CHROMA_DIR.exists():
        raise RuntimeError(
            f"ChromaDB not found at {CHROMA_DIR}. Run `python 05-rag/01-basic-rag/ingest.py` first."
        )
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key,
    )
    store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    if store._collection.count() == 0:
        raise RuntimeError(
            f"Chroma collection '{COLLECTION_NAME}' is empty. Run `ingest.py` first."
        )
    return store


def retrieve_and_rerank(
    question: str,
    vector_store: Chroma,
    reranker: CrossEncoder,
    recall_n: int = 8,
    top_k: int = 2,
) -> tuple[list[RankedChunk], list[RankedChunk]]:
    """Run Stage 1 vector recall followed by Stage 2 cross-encoder reranking."""
    stage1 = vector_store.similarity_search_with_score(question, k=recall_n)
    if not stage1:
        return [], []

    pairs = [(question, doc.page_content) for doc, _ in stage1]
    scores = reranker.predict(pairs)

    ranked = [
        RankedChunk(
            doc=doc,
            bi_rank=idx + 1,
            bi_distance=float(dist),
            rerank_score=float(ce_score),
        )
        for idx, ((doc, dist), ce_score) in enumerate(zip(stage1, scores))
    ]

    reranked = sorted(ranked, key=lambda item: item.rerank_score, reverse=True)
    for new_idx, item in enumerate(reranked, start=1):
        item.rerank_rank = new_idx

    return ranked, reranked[:top_k]


def answer_with_reranked(
    question: str,
    top_chunks: list[RankedChunk],
    llm: ChatGoogleGenerativeAI,
) -> str:
    """Generate a strictly grounded answer from the top-K reranked chunks."""
    context_blocks = [
        (
            f"[Source: {c.doc.metadata.get('source', '?')} | "
            f"chunk {c.doc.metadata.get('chunk_index', '?')} | "
            f"rerank_score={c.rerank_score:.3f}]\n{c.doc.page_content}"
        )
        for c in top_chunks
    ]
    context_text = "\n\n---\n\n".join(context_blocks)
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Context:\n{context_text}\n\nQuestion: {question}"),
        ]
    )
    return str(response.content).strip()


def print_comparison(
    label: str,
    question: str,
    all_candidates: list[RankedChunk],
    top_chunks: list[RankedChunk],
    answer: str,
) -> None:
    """Display Stage 1 vs Stage 2 rankings so rank promotions are clearly visible."""
    print(f"\n=== {label} ===")
    print(f"Q: {question}")
    print("Rerank Comparison (sorted by Stage 2 Cross-Encoder score):")
    ordered = sorted(all_candidates, key=lambda c: c.rerank_rank)
    for item in ordered[:5]:
        src = item.doc.metadata.get("source", "?")
        idx = item.doc.metadata.get("chunk_index", "?")
        shift = item.bi_rank - item.rerank_rank
        shift_str = f"+{shift}" if shift > 0 else str(shift)
        marker = " *KEEP*" if item in top_chunks else ""
        print(
            f"  #{item.rerank_rank} (was #{item.bi_rank}, shift {shift_str:>2}) | "
            f"ce={item.rerank_score:>6.3f} | dist={item.bi_distance:.4f} | "
            f"{src}::chunk_{idx}{marker}"
        )
    print(f"A: {answer}")


def main() -> None:
    api_key = get_api_key()
    vector_store = load_vector_store(api_key)
    print(f"Loading CrossEncoder ({RERANKER_MODEL})...")
    reranker = CrossEncoder(RERANKER_MODEL)
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    test_queries = [
        (
            "Test 1: Dead Letter Queue (Paraphrased Failure Query)",
            "Where does a failed event go after all retries are exhausted?",
        ),
        (
            "Test 2: Bearer Header Rejection (Negation Matching)",
            "What happens if I send an API key in Authorization Bearer?",
        ),
        (
            "Test 3: Monthly Refund Policy (Colloquial Paraphrase)",
            "Can I get my money back on a monthly subscription?",
        ),
    ]

    for label, question in test_queries:
        candidates, top_chunks = retrieve_and_rerank(
            question, vector_store, reranker, recall_n=8, top_k=2
        )
        answer = answer_with_reranked(question, top_chunks, llm)
        print_comparison(label, question, candidates, top_chunks, answer)


if __name__ == "__main__":
    main()
