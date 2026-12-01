# WHY THIS FILE EXISTS:
# Phase 6.2.2 — Semantic Long-Term Memory with ChromaDB.
# Extracts durable user facts (name, role, preferences, workspace) from Session 1
# using Pydantic structured output, persists them into ChromaDB, and recalls only
# semantically relevant memories in a completely fresh Session 2.

from __future__ import annotations

import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from pydantic import BaseModel, Field

CHAT_MODEL = "gemini-2.5-flash"
EMBED_MODEL = "models/gemini-embedding-001"
MEMORY_DIR = Path(__file__).resolve().parent / "chroma_db"
COLLECTION_NAME = "user_long_term_facts"


class ExtractedFacts(BaseModel):
    """Durable user facts worth remembering across future sessions."""

    facts: list[str] = Field(
        default_factory=list,
        description="Short standalone factual statements about the user, preferences, or setup.",
    )


def get_api_key() -> str:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    return api_key


def open_memory_store(api_key: str) -> Chroma:
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBED_MODEL, google_api_key=api_key)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(MEMORY_DIR),
    )


def extract_and_store_facts(
    extractor_llm,
    store: Chroma,
    user_id: str,
    conversation_snippet: str,
) -> list[str]:
    """Extract durable facts from a session and upsert them idempotently into ChromaDB."""
    result: ExtractedFacts = extractor_llm.invoke(
        [
            SystemMessage(
                content=(
                    "Extract durable user facts (name, preferred language/framework, "
                    "workspace IDs, preferences) as standalone third-person sentences. "
                    "Ignore transient greetings."
                )
            ),
            HumanMessage(content=conversation_snippet),
        ]
    )
    if not result.facts:
        return []

    docs = [
        Document(page_content=fact, metadata={"user_id": user_id})
        for fact in result.facts
    ]
    ids = [
        f"{user_id}::{hashlib.sha256(fact.encode('utf-8')).hexdigest()[:12]}"
        for fact in result.facts
    ]
    store.add_documents(documents=docs, ids=ids)
    return result.facts


def answer_with_long_term_memory(
    chat_llm: ChatGoogleGenerativeAI,
    store: Chroma,
    user_id: str,
    question: str,
) -> tuple[list[str], str]:
    """Retrieve user-scoped semantic memories and answer a fresh-session query."""
    hits = store.similarity_search(question, k=5, filter={"user_id": user_id})
    memories = [doc.page_content for doc in hits]
    memory_block = "\n".join(f"- {m}" for m in memories) or "(no stored memories)"

    resp = chat_llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a personalized assistant. Use the recalled user memories "
                    "below to tailor your response accurately.\n\n"
                    f"Recalled Memories:\n{memory_block}"
                )
            ),
            HumanMessage(content=question),
        ]
    )
    return memories, str(resp.content).strip()


def main() -> None:
    api_key = get_api_key()
    base_llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)
    extractor_llm = base_llm.with_structured_output(ExtractedFacts)
    store = open_memory_store(api_key)

    user_id = "user_praty"
    session1_text = (
        "User: Hey, I'm Praty. I build Python AI agents using LangGraph and Gemini, "
        "my staging workspace is ws_dev_12, and I prefer concise bullet-point answers."
    )

    print("=== Session 1: Extracting & Persisting Long-Term Facts ===")
    stored = extract_and_store_facts(extractor_llm, store, user_id, session1_text)
    for fact in stored:
        print(f"  + Stored fact: {fact}")

    print("\n=== Session 2 (Fresh Chat): Semantic Recall ===")
    question = "Give me a quick reminder of my tech stack and workspace ID."
    recalled, answer = answer_with_long_term_memory(base_llm, store, user_id, question)
    print("Recalled:", recalled)
    print(f"A: {answer}")
    assert "ws_dev_12" in answer and ("LangGraph" in answer or "Gemini" in answer)


if __name__ == "__main__":
    main()
