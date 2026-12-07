from __future__ import annotations

import asyncio
import os
from typing import Any, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


class ETLState(TypedDict):
    """Shared state between the root monitor graph and the nested ETL subgraph."""

    pipeline_name: str
    rows_extracted: int
    rows_loaded: int
    dropped_nulls: int
    summary: str


def extract_chunk_text(content: Any) -> str:
    """Normalize str or list-of-dict Gemini message chunk content into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return ""


async def extract_batch(state: ETLState) -> dict:
    """Subgraph Node 1: Simulate async extraction while emitting custom progress telemetry."""
    writer = get_stream_writer()
    writer({"stage": "extract", "status": "starting", "pct": 10, "pipeline": state["pipeline_name"]})
    await asyncio.sleep(0.15)
    rows = 12_500
    writer({"stage": "extract", "status": "complete", "pct": 40, "rows_extracted": rows})
    return {"rows_extracted": rows}


async def transform_batch(state: ETLState) -> dict:
    """Subgraph Node 2: Deduplicate & clean rows while streaming custom metrics."""
    writer = get_stream_writer()
    writer({"stage": "transform", "status": "validating_schema", "pct": 65})
    await asyncio.sleep(0.15)
    dropped = 42
    loaded = state["rows_extracted"] - dropped
    writer(
        {
            "stage": "transform",
            "status": "complete",
            "pct": 85,
            "rows_loaded": loaded,
            "dropped_nulls": dropped,
        }
    )
    return {"rows_loaded": loaded, "dropped_nulls": dropped}


def build_etl_subgraph():
    """Compile the nested ETL worker subgraph."""
    sub = StateGraph(ETLState)
    sub.add_node("extract_batch", extract_batch)
    sub.add_node("transform_batch", transform_batch)
    sub.add_edge(START, "extract_batch")
    sub.add_edge("extract_batch", "transform_batch")
    sub.add_edge("transform_batch", END)
    return sub.compile()


async def summarize_run(state: ETLState) -> dict:
    """Root Node: Stream an LLM run summary and emit a final 100% custom event."""
    writer = get_stream_writer()
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)

    prompt = (
        f"Pipeline '{state['pipeline_name']}' extracted {state['rows_extracted']:,} rows, "
        f"quarantined {state['dropped_nulls']} null records, and loaded {state['rows_loaded']:,} rows. "
        "Write a crisp 2-sentence SRE/DataOps run summary."
    )
    response = await llm.ainvoke(
        [
            SystemMessage(content="You are a concise DataOps pipeline monitor."),
            HumanMessage(content=prompt),
        ]
    )
    summary_text = extract_chunk_text(response.content)
    writer({"stage": "publish", "status": "done", "pct": 100})
    return {"summary": summary_text}


def build_monitor_graph():
    """Compile the parent pipeline monitor graph wrapping the ETL subgraph."""
    graph = StateGraph(ETLState)
    graph.add_node("etl_worker", build_etl_subgraph())
    graph.add_node("summarize_run", summarize_run)
    graph.add_edge(START, "etl_worker")
    graph.add_edge("etl_worker", "summarize_run")
    graph.add_edge("summarize_run", END)
    return graph.compile()


def initial_state() -> ETLState:
    return {
        "pipeline_name": "orders_warehouse_sync",
        "rows_extracted": 0,
        "rows_loaded": 0,
        "dropped_nulls": 0,
        "summary": "",
    }


async def demo_multi_mode_streaming(app) -> None:
    """Part 1: Consume updates, messages, and custom events across subgraphs=True."""
    print("--- Part 1: stream_mode=['updates', 'messages', 'custom'], subgraphs=True ---")
    token_header_printed = False

    async for namespace, mode, chunk in app.astream(
        initial_state(),
        stream_mode=["updates", "messages", "custom"],
        subgraphs=True,
    ):
        ns_label = "/".join(namespace) if namespace else "root"

        if mode == "custom":
            if token_header_printed:
                print()
                token_header_printed = False
            print(f"[CUSTOM  | {ns_label}] {chunk}")

        elif mode == "updates":
            if token_header_printed:
                print()
                token_header_printed = False
            for node_name, delta in chunk.items():
                keys = list(delta.keys()) if isinstance(delta, dict) else []
                print(f"[UPDATE  | {ns_label}] node={node_name}, updated_keys={keys}")

        elif mode == "messages":
            msg_chunk, metadata = chunk
            text = extract_chunk_text(getattr(msg_chunk, "content", ""))
            if text:
                if not token_header_printed:
                    node_tag = metadata.get("langgraph_node", "?")
                    print(f"[TOKENS  | {ns_label} ({node_tag})]: ", end="", flush=True)
                    token_header_printed = True
                print(text, end="", flush=True)

    if token_header_printed:
        print()


async def demo_astream_events_v3(app) -> None:
    """Part 2: Use LangGraph 1.2's AsyncGraphRunStream projections via version='v3'."""
    print("\n--- Part 2: async with await app.astream_events(..., version='v3') as run ---")
    streamed_chars = 0

    async with await app.astream_events(initial_state(), version="v3") as run:
        async for msg_stream in run.messages:
            print(f"[v3 run.messages | node={msg_stream.node}]: ", end="", flush=True)
            async for delta in msg_stream.text:
                streamed_chars += len(delta)
                print(delta, end="", flush=True)
            print()
        final_state = await run.output()

    print(f"Total streamed LLM characters via run.messages.text: {streamed_chars}")
    if final_state:
        print(f"Final state rows_loaded={final_state.get('rows_loaded', 0):,}")


async def async_main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 07-04: LangGraph Streaming Modes & astream_events(v3) ===\n")
    app = build_monitor_graph()
    await demo_multi_mode_streaming(app)
    await demo_astream_events_v3(app)


if __name__ == "__main__":
    asyncio.run(async_main())
