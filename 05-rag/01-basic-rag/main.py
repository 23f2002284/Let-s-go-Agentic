# WHY THIS FILE EXISTS:
# Step 2 of Basic RAG (Phase 5.1) — Online Retrieval & Grounded Generation.
# Loads the persisted ChromaDB index, retrieves top-K chunks with similarity
# scores, and asks Gemini to answer strictly from the retrieved context.

from __future__ import annotations

from dataclasses import dataclass
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from ingest import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, get_api_key

CHAT_MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = """You are a strict documentation assistant for PulseAPI.
Answer the user's question ONLY using the provided context chunks.
Rules:
1. Cite the source filename(s) in square brackets, e.g. [authentication.txt].
2. If the context does not contain enough information to answer, reply exactly:
   "I don't have that information in the docs."
3. Never use outside knowledge or guess missing details."""


@dataclass
class RAGResult:
    """Structured result from a single Basic RAG query."""

    question: str
    answer: str
    retrieved: list[tuple[Document, float]]


def load_vector_store(api_key: str) -> Chroma:
    """Load the persisted Chroma collection, failing loudly if not indexed yet."""
    if not CHROMA_DIR.exists():
        raise RuntimeError(
            f"Chroma store not found at {CHROMA_DIR}. Run `python ingest.py` first."
        )

    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key,
    )
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    if vector_store._collection.count() == 0:
        raise RuntimeError(
            f"Chroma collection '{COLLECTION_NAME}' is empty. Run `python ingest.py` first."
        )
    return vector_store


def format_context(retrieved: list[tuple[Document, float]]) -> str:
    """Format retrieved chunks with source metadata for the LLM prompt."""
    blocks: list[str] = []
    for doc, score in retrieved:
        source = doc.metadata.get("source", "unknown")
        chunk_idx = doc.metadata.get("chunk_index", "?")
        blocks.append(
            f"[Source: {source} | chunk {chunk_idx} | distance={score:.4f}]\n{doc.page_content}"
        )
    return "\n\n---\n\n".join(blocks)


def ask_rag(
    question: str,
    vector_store: Chroma,
    llm: ChatGoogleGenerativeAI,
    k: int = 3,
) -> RAGResult:
    """Retrieve top-k chunks and generate a strictly grounded answer."""
    retrieved = vector_store.similarity_search_with_score(question, k=k)
    context_text = format_context(retrieved)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Context:\n{context_text}\n\nQuestion: {question}"),
    ]
    response = llm.invoke(messages)
    return RAGResult(
        question=question,
        answer=str(response.content).strip(),
        retrieved=retrieved,
    )


def print_result(label: str, result: RAGResult) -> None:
    """Display retrieved chunks, distance scores, and final grounded answer."""
    print(f"\n=== {label} ===")
    print(f"Q: {result.question}")
    print("Retrieved chunks (lower L2 distance = closer match):")
    for doc, score in result.retrieved:
        src = doc.metadata.get("source", "?")
        idx = doc.metadata.get("chunk_index", "?")
        snippet = doc.page_content.replace("\n", " ")[:65]
        print(f"  - {src}::chunk_{idx} (dist={score:.4f}): {snippet}...")
    print(f"A: {result.answer}")


def main() -> None:
    api_key = get_api_key()
    vector_store = load_vector_store(api_key)
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    )

    test_cases = [
        ("Test 1: Single-Doc Lookup", "What HTTP header must I use for PulseAPI authentication?"),
        (
            "Test 2: Cross-Doc Synthesis",
            "How long is the old key grace period after rotation, and what is the webhook timeout?",
        ),
        (
            "Test 3: Split-Chunk Edge Case",
            "What is the delay before Attempt 5 of a failed webhook retry?",
        ),
        (
            "Test 4: Out-of-Corpus Negative Test",
            "Does PulseAPI support GraphQL subscriptions or OAuth2 PKCE?",
        ),
    ]

    for label, question in test_cases:
        result = ask_rag(question, vector_store, llm, k=3)
        print_result(label, result)


if __name__ == "__main__":
    main()
