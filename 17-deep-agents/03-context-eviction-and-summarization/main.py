from __future__ import annotations

import os
from typing import Any

from deepagents import create_deep_agent
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

BURIED_INCIDENTS = {
    412: "2026-12-07T14:11:02Z CRITICAL [checkout-prod] ERR_DB_DEADLOCK_77: Deadlock detected on table `order_locks` (tx_id=88412)",
    789: "2026-12-07T14:17:45Z CRITICAL [checkout-prod] ERR_REDIS_SPLIT_19: Sentinel quorum lost for shard-02 during failover",
    1044: "2026-12-07T14:22:18Z CRITICAL [checkout-prod] ERR_STRIPE_TIMEOUT_54: Upstream gateway timed out after 10000ms (idempotency_key=ord-991)",
}


@tool
def fetch_service_log_dump(service: str) -> str:
    """Fetch the raw 1,200-line production log dump (~110KB) for a microservice."""
    lines: list[str] = []
    for line_no in range(1, 1201):
        if line_no in BURIED_INCIDENTS:
            lines.append(f"L{line_no:04d} {BURIED_INCIDENTS[line_no]}")
        else:
            lines.append(
                f"L{line_no:04d} 2026-12-07T14:00:{line_no % 60:02d}Z INFO [{service}] "
                f"healthcheck_ok worker={line_no % 8} latency_ms={18 + (line_no % 25)} req_id=rq-{line_no:05d}"
            )
    payload = "\n".join(lines)
    print(f"  [Tool: fetch_service_log_dump] Generated {len(lines)} lines ({len(payload):,} chars raw)")
    return payload


def extract_text(content: Any) -> str:
    """Normalize str or list-of-dict Gemini content blocks into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
    return str(content)


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 17-03: DeepAgents Automatic Context Eviction (/large_tool_results/) ===\n")

    agent = create_deep_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        tools=[fetch_service_log_dump],
        system_prompt=(
            "You are an SRE Log Explorer.\n"
            "When a large tool result is offloaded/evicted to `/large_tool_results/...`, "
            "do NOT read the whole file at once — call `grep` with `output_mode='content'` "
            "to inspect matching line numbers and text, and use `read_file` with small `offset`/`limit` "
            "only if surrounding context is needed."
        ),
    )

    prompt = (
        "Fetch the log dump for `checkout-prod` using `fetch_service_log_dump`, "
        "find ALL CRITICAL incidents inside it (with exact line numbers and error codes), "
        "and summarize them concisely."
    )

    evicted_files: list[str] = []
    final_messages: list[Any] = []

    for update in agent.stream({"messages": [HumanMessage(content=prompt)]}, stream_mode="updates"):
        for node_name, delta in update.items():
            if not isinstance(delta, dict):
                continue
            if "files" in delta and isinstance(delta["files"], dict):
                for path in delta["files"]:
                    if path not in evicted_files:
                        evicted_files.append(path)
                        print(f"  [VFS Eviction] Stored large output at: {path}")
            for msg in delta.get("messages", []):
                final_messages.append(msg)
                if isinstance(msg, ToolMessage):
                    preview = extract_text(msg.content).replace("\n", " ")[:130]
                    print(f"  [ToolMessage ({msg.name}) | {len(extract_text(msg.content)):,} chars]: {preview}...")
                elif getattr(msg, "tool_calls", None):
                    calls = [(tc["name"], tc["args"]) for tc in msg.tool_calls]
                    print(f"  [Agent -> Tools]: {calls}")

    print(f"\nEvicted VFS files created: {evicted_files}")
    if final_messages:
        print(f"\nFinal Incident Summary:\n{extract_text(final_messages[-1].content)}")


if __name__ == "__main__":
    main()
