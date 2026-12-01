# WHY THIS FILE EXISTS:
# Phase 5.3.2 — Live Token & Event Streaming Agent.
# Reuses the async LangGraph agent from 5.3.1 and consumes astream_events(version="v2")
# to display tool lifecycle events in real time, stream answer tokens progressively
# to stdout, and measure Time-to-First-Token (TTFT) vs total latency.

from __future__ import annotations

import asyncio
import importlib.util
import sys
import time
from pathlib import Path

from langchain_core.messages import HumanMessage

ASYNC_TOOLS_PATH = Path(__file__).resolve().parent.parent / "01-async-tool-calls" / "main.py"
_spec = importlib.util.spec_from_file_location("async_tools_module", ASYNC_TOOLS_PATH)
assert _spec and _spec.loader
async_tools = importlib.util.module_from_spec(_spec)
sys.modules["async_tools_module"] = async_tools
_spec.loader.exec_module(async_tools)


def extract_text_from_chunk(content) -> str:
    """Normalize AIMessageChunk.content (str or list of content blocks) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "".join(parts)
    return ""


async def stream_agent_turn(app, question: str) -> dict:
    """Stream tool events and final text tokens for a single user query."""
    print(f"\nQ: {question}\n")
    t_start = time.perf_counter()
    ttft_s: float | None = None
    chunk_count = 0
    started_answer = False

    async for event in app.astream_events(
        {"messages": [HumanMessage(content=question)], "steps": 0},
        version="v2",
    ):
        kind = event["event"]
        name = event.get("name", "")

        if kind == "on_tool_start":
            tool_input = event.get("data", {}).get("input", {})
            print(f"[tool start] {name}({tool_input})", flush=True)

        elif kind == "on_tool_end":
            elapsed_ms = (time.perf_counter() - t_start) * 1000
            print(f"[tool done ] {name} @ {elapsed_ms:.0f}ms", flush=True)

        elif kind == "on_chat_model_stream":
            chunk = event.get("data", {}).get("chunk")
            if chunk is None:
                continue
            # Ignore partial tool-call JSON chunks; stream only human-readable text.
            if getattr(chunk, "tool_call_chunks", None):
                continue
            text = extract_text_from_chunk(getattr(chunk, "content", ""))
            if not text:
                continue

            if not started_answer:
                ttft_s = time.perf_counter() - t_start
                print("\nAssistant: ", end="", flush=True)
                started_answer = True

            chunk_count += 1
            print(text, end="", flush=True)

    total_s = time.perf_counter() - t_start
    print()  # newline after streamed response
    return {
        "chunks": chunk_count,
        "ttft_s": ttft_s if ttft_s is not None else total_s,
        "total_s": total_s,
    }


async def main() -> None:
    api_key = async_tools.get_api_key()
    app = async_tools.build_async_agent(api_key)

    print("=== Phase 5.3.2: Streaming Agent (Tools + Live Tokens) ===")
    stats = await stream_agent_turn(
        app,
        "Give me a crisp health summary for workspace ws_alpha99 with 3 bullet points and a recommendation.",
    )
    print(
        f"\n[Stream Stats] chunks={stats['chunks']} | "
        f"TTFT={stats['ttft_s']:.3f}s | Total={stats['total_s']:.3f}s"
    )
    assert stats["chunks"] >= 1, "Expected at least one streamed text chunk."


if __name__ == "__main__":
    asyncio.run(main())
