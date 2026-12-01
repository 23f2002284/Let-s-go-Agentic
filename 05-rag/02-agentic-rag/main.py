# WHY THIS FILE EXISTS:
# Phase 5.1.2 — Agentic RAG using a bounded LangGraph StateGraph.
# Unlike Basic RAG (which always retrieves unconditionally), this agent decides
# whether to search PulseAPI docs, splits compound questions into focused
# sub-queries, and enforces a strict max search-round budget.

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_chroma import Chroma
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

# Reuse the persisted Chroma index and config from 01-basic-rag without duplicating docs.
BASIC_RAG_DIR = Path(__file__).resolve().parent.parent / "01-basic-rag"
if str(BASIC_RAG_DIR) not in sys.path:
    sys.path.insert(0, str(BASIC_RAG_DIR))

from ingest import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, get_api_key  # noqa: E402

CHAT_MODEL = "gemini-2.5-flash"
MAX_SEARCH_STEPS = 4

SYSTEM_PROMPT = """You are a helpful AI assistant that also has access to PulseAPI documentation.

Decision rules:
1. If the user asks a general knowledge or programming question unrelated to PulseAPI
   (e.g., general concepts like HMAC, HTTP status codes, Python syntax), answer directly
   WITHOUT calling `search_pulseapi_docs`.
2. If the user asks ANYTHING about PulseAPI (authentication, keys, webhooks, billing,
   pricing, supported features, limits), you MUST call `search_pulseapi_docs` first.
   Never guess PulseAPI facts from memory.
3. For compound PulseAPI questions (multiple topics), call `search_pulseapi_docs` with
   separate, focused sub-queries.
4. Always cite source filenames like [authentication.txt] for PulseAPI answers.
5. If after searching the docs do not contain the answer, say clearly:
   "I searched the PulseAPI docs, and that information is not covered." """


class AgenticRAGState(TypedDict):
    """Graph state holding conversation messages and bounded search step count."""

    messages: Annotated[list[AnyMessage], add_messages]
    search_count: int


def load_vector_store(api_key: str) -> Chroma:
    """Load the persisted ChromaDB index from 01-basic-rag, failing loudly if missing."""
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


def make_retriever_tool(vector_store: Chroma):
    """Create the search_pulseapi_docs tool bound to a specific Chroma vector store."""

    @tool
    def search_pulseapi_docs(query: str) -> str:
        """Search the PulseAPI documentation for specific topics.

        Use this ONLY for questions about PulseAPI (authentication, API keys,
        webhooks, retries, billing, refunds, rate limits, or supported features).
        For compound questions, call this with short, focused sub-queries.

        Args:
            query: A focused search query string (under 300 characters).

        Returns:
            Top matching documentation excerpts with source filenames and L2 distance.
        """
        cleaned = query.strip()
        if not cleaned or len(cleaned) > 300:
            raise ValueError("Search query must be non-empty and under 300 characters.")

        results = vector_store.similarity_search_with_score(cleaned, k=2)
        if not results:
            return "No matching chunks found in PulseAPI docs."

        formatted: list[str] = []
        for doc, score in results:
            src = doc.metadata.get("source", "unknown")
            idx = doc.metadata.get("chunk_index", "?")
            formatted.append(
                f"[Source: {src} | chunk {idx} | distance={score:.4f}]\n{doc.page_content}"
            )
        return "\n\n---\n\n".join(formatted)

    return search_pulseapi_docs


def build_agentic_rag_graph(api_key: str):
    """Construct and compile the bounded Agentic RAG LangGraph."""
    vector_store = load_vector_store(api_key)
    search_tool = make_retriever_tool(vector_store)
    tools_by_name = {search_tool.name: search_tool}

    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).bind_tools([search_tool])

    def agent_node(state: AgenticRAGState) -> dict:
        messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        response = llm.invoke(messages)
        return {"messages": [response]}

    def tools_node(state: AgenticRAGState) -> dict:
        last_msg = state["messages"][-1]
        if not isinstance(last_msg, AIMessage) or not last_msg.tool_calls:
            return {}

        tool_messages: list[ToolMessage] = []
        for call in last_msg.tool_calls:
            tool_fn = tools_by_name.get(call["name"])
            if tool_fn is None:
                output = f"Error: unknown tool '{call['name']}'"
            else:
                output = tool_fn.invoke(call["args"])
            tool_messages.append(
                ToolMessage(content=str(output), tool_call_id=call["id"])
            )

        return {
            "messages": tool_messages,
            "search_count": state["search_count"] + 1,
        }

    def limit_reached_node(state: AgenticRAGState) -> dict:
        return {
            "messages": [
                AIMessage(
                    content="Stopped: reached maximum search budget without finding a confident answer."
                )
            ]
        }

    def route_after_agent(state: AgenticRAGState) -> str:
        last_msg = state["messages"][-1]
        if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
            if state["search_count"] >= MAX_SEARCH_STEPS:
                return "limit_reached"
            return "tools"
        return END

    graph = StateGraph(AgenticRAGState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tools_node)
    graph.add_node("limit_reached", limit_reached_node)

    graph.add_edge(START, "agent")
    graph.add_conditional_edges(
        "agent",
        route_after_agent,
        {"tools": "tools", "limit_reached": "limit_reached", END: END},
    )
    graph.add_edge("tools", "agent")
    graph.add_edge("limit_reached", END)

    return graph.compile()


def run_query(app, label: str, question: str) -> None:
    """Invoke the Agentic RAG graph and print the tool-call trace + final answer."""
    print(f"\n=== {label} ===")
    print(f"Q: {question}")

    final_state = app.invoke({"messages": [HumanMessage(content=question)], "search_count": 0})

    issued_queries: list[str] = []
    for msg in final_state["messages"]:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                issued_queries.append(f"{call['name']}({call['args']})")

    print(f"Search rounds: {final_state['search_count']} | Tool calls: {len(issued_queries)}")
    for q in issued_queries:
        print(f"  -> {q}")

    final_answer = final_state["messages"][-1].content
    print(f"A: {final_answer}")


def main() -> None:
    # Clear GOOGLE_API_KEY conflict only if unset; get_api_key reads .env cleanly.
    api_key = get_api_key()
    os.environ.setdefault("GEMINI_API_KEY", api_key)

    app = build_agentic_rag_graph(api_key)

    tests = [
        (
            "Test 1: General Knowledge (Should Skip Retrieval)",
            "In one concise sentence, what is HMAC-SHA256 used for?",
        ),
        (
            "Test 2: Compound PulseAPI Query (Should Decompose Searches)",
            "What is the PulseAPI key rotation grace period, and how long is the webhook delivery timeout?",
        ),
        (
            "Test 3: Out-of-Corpus PulseAPI Query (Should Search, Fail Cleanly & Stop)",
            "Does PulseAPI support GraphQL subscriptions or OAuth2 PKCE?",
        ),
    ]

    for label, question in tests:
        run_query(app, label, question)


if __name__ == "__main__":
    main()
