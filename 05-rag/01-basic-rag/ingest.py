# WHY THIS FILE EXISTS:
# Step 1 of Basic RAG (Phase 5.1) — Offline Indexing Pipeline.
# Reads raw .txt documents, splits them into overlapping chunks, computes
# Gemini embeddings, and persists them idempotently in a local ChromaDB store.

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "pulseapi_docs"
EMBEDDING_MODEL = "models/gemini-embedding-001"


def get_api_key() -> str:
    """Resolve the Gemini API key from environment variables, failing loudly if missing."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing GEMINI_API_KEY (or GOOGLE_API_KEY). Add it to your .env file."
        )
    return api_key


def load_text_documents(docs_dir: Path) -> list[Document]:
    """Load all .txt files from docs_dir into LangChain Document objects."""
    if not docs_dir.exists():
        raise FileNotFoundError(f"Docs directory not found: {docs_dir}")

    txt_files = sorted(docs_dir.glob("*.txt"))
    if not txt_files:
        raise ValueError(f"No .txt files found in {docs_dir}")

    documents: list[Document] = []
    for path in txt_files:
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(
            Document(
                page_content=text,
                metadata={"source": path.name},
            )
        )
    return documents


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 400,
    chunk_overlap: int = 80,
) -> tuple[list[Document], list[str]]:
    """Split documents into overlapping chunks and assign deterministic IDs."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[Document] = []
    chunk_ids: list[str] = []

    for doc in documents:
        source = doc.metadata["source"]
        doc_chunks = splitter.split_documents([doc])
        for idx, chunk in enumerate(doc_chunks):
            chunk.metadata["chunk_index"] = idx
            chunks.append(chunk)
            chunk_ids.append(f"{source}::chunk_{idx}")

    return chunks, chunk_ids


def build_vector_store(
    chunks: list[Document],
    chunk_ids: list[str],
    api_key: str,
) -> Chroma:
    """Embed chunks with Gemini and upsert them into persistent ChromaDB."""
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key,
    )
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    # Using deterministic IDs makes indexing idempotent across repeated runs.
    vector_store.add_documents(documents=chunks, ids=chunk_ids)
    return vector_store


def main() -> None:
    print("=== Phase 5.1 Step 1: Document Chunking & ChromaDB Indexing ===")
    api_key = get_api_key()

    documents = load_text_documents(DOCS_DIR)
    print(f"Loaded {len(documents)} source files: {[d.metadata['source'] for d in documents]}")

    chunks, chunk_ids = chunk_documents(documents)
    print(f"Created {len(chunks)} chunks (chunk_size=400, overlap=80):\n")
    for cid, chunk in zip(chunk_ids, chunks):
        preview = chunk.page_content.replace("\n", " ")[:75]
        print(f"  - {cid} ({len(chunk.page_content)} chars): {preview}...")

    print(f"\nEmbedding with {EMBEDDING_MODEL} and writing to {CHROMA_DIR}...")
    vector_store = build_vector_store(chunks, chunk_ids, api_key)
    total_count = vector_store._collection.count()
    print(f"Done! Chroma collection '{COLLECTION_NAME}' now holds {total_count} chunks.")


if __name__ == "__main__":
    main()
