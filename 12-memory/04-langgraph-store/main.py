from __future__ import annotations

import hashlib
import os
from typing import Annotated, Any, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "models/gemini-embedding-001"
EMBEDDING_DIMS = 3072


class MentorState(TypedDict):
    """Per-thread conversational state managed by the checkpointer."""

    messages: Annotated[list, add_messages]


class ExtractedInsights(BaseModel):
    """Structured learner preferences and struggle points distilled from a turn."""

    analogy_preference: str | None = Field(
        default=None,
        description="Preferred learning style or background language if mentioned (e.g. 'Rust-to-Python analogies').",
    )
    struggle_summary: str | None = Field(
        default=None,
        description="Concise summary of any technical concept the learner struggled with or confused.",
    )
    topic_tag: str | None = Field(
        default=None,
        description="Short topic slug like 'asyncio' or 'sql-joins'.",
    )


def extract_text(content: Any) -> str:
    """Normalize string or content-block list responses into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
    return str(content)


def recall_and_teach(
    state: MentorState,
    config: RunnableConfig,
    *,
    store: BaseStore,
) -> dict:
    """Node 1: Retrieve user profile + semantic mistake memories from BaseStore and reply."""
    user_id = config["configurable"]["user_id"]
    latest_question = extract_text(state["messages"][-1].content)

    # 1. Exact lookup for durable profile preferences
    profile_ns = ("mentors", user_id, "profile")
    profile_item = store.get(profile_ns, "preferences")
    profile_text = (
        profile_item.value.get("analogy_preference", "None recorded")
        if profile_item
        else "None recorded"
    )

    # 2. Semantic search across past mistakes / struggle notes
    mistakes_ns = ("mentors", user_id, "mistakes")
    hits = store.search(mistakes_ns, query=latest_question, limit=2)
    mistake_lines = [
        f"- [{hit.value.get('topic', 'general')}] {hit.value.get('summary', '')} "
        f"(score={hit.score:.3f})"
        for hit in hits
    ]
    mistakes_text = "\n".join(mistake_lines) if mistake_lines else "None recorded"

    print(f"[Node: recall_and_teach | user={user_id}]")
    print(f"  Profile memory: {profile_text}")
    print(f"  Semantic hits ({len(hits)}): {mistakes_text if hits else 'none'}")

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    system = SystemMessage(
        content=(
            "You are an adaptive coding mentor.\n"
            f"Learner analogy preference: {profile_text}\n"
            f"Relevant past struggles recalled across sessions:\n{mistakes_text}\n\n"
            "Tailor your explanation to their analogy preference and proactively connect back to "
            "any relevant past struggle if helpful. Keep the answer concise (3-5 sentences)."
        )
    )
    reply = llm.invoke([system, *state["messages"]])
    return {"messages": [AIMessage(content=extract_text(reply.content))]}


def extract_and_save_memories(
    state: MentorState,
    config: RunnableConfig,
    *,
    store: BaseStore,
) -> dict:
    """Node 2: Distill new preferences or struggles from the latest user turn into BaseStore."""
    user_id = config["configurable"]["user_id"]
    # Find the latest HumanMessage in the current turn
    user_msg = next(
        (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        None,
    )
    if user_msg is None:
        return {}

    extractor = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(ExtractedInsights)
    insights = extractor.invoke(
        [
            SystemMessage(
                content=(
                    "Extract durable learner preferences or technical struggles from the user's message. "
                    "Return null for any field not explicitly evidenced."
                )
            ),
            HumanMessage(content=extract_text(user_msg.content)),
        ]
    )

    if insights.analogy_preference:
        store.put(
            ("mentors", user_id, "profile"),
            "preferences",
            {"analogy_preference": insights.analogy_preference},
        )
        print(f"  [Store PUT profile] ({user_id}) -> {insights.analogy_preference}")

    if insights.struggle_summary:
        key = hashlib.sha256(insights.struggle_summary.encode("utf-8")).hexdigest()[:10]
        store.put(
            ("mentors", user_id, "mistakes"),
            f"mistake-{key}",
            {
                "topic": insights.topic_tag or "general",
                "summary": insights.struggle_summary,
            },
        )
        print(f"  [Store PUT mistake] ({user_id}) -> {insights.struggle_summary}")

    return {}


def build_mentor_graph(store: BaseStore):
    """Compile the mentor StateGraph with both a checkpointer and a cross-thread BaseStore."""
    graph = StateGraph(MentorState)
    graph.add_node("recall_and_teach", recall_and_teach)
    graph.add_node("extract_and_save_memories", extract_and_save_memories)

    graph.add_edge(START, "recall_and_teach")
    graph.add_edge("recall_and_teach", "extract_and_save_memories")
    graph.add_edge("extract_and_save_memories", END)

    return graph.compile(checkpointer=MemorySaver(), store=store)


def main() -> None:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL, google_api_key=api_key)
    store = InMemoryStore(
        index={
            "dims": EMBEDDING_DIMS,
            "embed": embeddings,
            "fields": ["summary"],
        }
    )
    app = build_mentor_graph(store)

    print("=== Lesson 12-04: Native LangGraph BaseStore (Cross-Thread Namespaces) ===\n")

    # Thread 1: Monday study session
    thread_1 = {"configurable": {"thread_id": "session-mon", "user_id": "alex"}}
    msg_1 = (
        "Hi! I'm coming from Rust, so I learn Python best via Rust-to-Python analogies. "
        "Lately I keep mixing up asyncio.gather vs asyncio.wait and how exceptions propagate."
    )
    print(f"--- Thread 1 (thread_id=session-mon) ---\nUser: {msg_1}")
    out_1 = app.invoke({"messages": [HumanMessage(content=msg_1)]}, config=thread_1)
    print(f"Mentor: {out_1['messages'][-1].content}\n")

    # Thread 2: Brand-new thread on Friday (empty checkpointer history, same user_id!)
    thread_2 = {"configurable": {"thread_id": "session-fri", "user_id": "alex"}}
    msg_2 = "Why did my concurrent coroutine script fail silently when one background task threw an error?"
    print(f"--- Thread 2 (NEW thread_id=session-fri, fresh history!) ---\nUser: {msg_2}")

    prior_thread_msgs = app.get_state(thread_2).values.get("messages", [])
    print(f"Checkpointer messages in session-fri before invoke: {len(prior_thread_msgs)}")

    out_2 = app.invoke({"messages": [HumanMessage(content=msg_2)]}, config=thread_2)
    print(f"Mentor: {out_2['messages'][-1].content}\n")


if __name__ == "__main__":
    main()
