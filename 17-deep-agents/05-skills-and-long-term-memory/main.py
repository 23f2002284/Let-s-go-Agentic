from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
SKILLS_DIR = LESSON_DIR / "skills"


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


def run_and_trace(agent: Any, prompt: str, thread_id: str) -> str:
    """Invoke agent with stream_mode='updates' and log any read_file/write_file tool calls."""
    config = {"configurable": {"thread_id": thread_id}}
    final_messages: list[Any] = []
    for update in agent.stream({"messages": [HumanMessage(content=prompt)]}, config=config, stream_mode="updates"):
        for _node, delta in update.items():
            if not isinstance(delta, dict):
                continue
            for msg in delta.get("messages", []):
                final_messages.append(msg)
                for tc in getattr(msg, "tool_calls", []) or []:
                    if tc["name"] in ("read_file", "write_file", "edit_file"):
                        target = tc["args"].get("file_path", "?")
                        print(f"  [Tool: {tc['name']}] path={target}")
    return extract_text(final_messages[-1].content) if final_messages else ""


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 17-05: SKILL.md Progressive Disclosure & /memories/ Learning ===\n")

    store = InMemoryStore()
    checkpointer = MemorySaver()

    backend = CompositeBackend(
        default=StateBackend(),
        routes={
            "/skills/": FilesystemBackend(root_dir=SKILLS_DIR, virtual_mode=True),
            "/memories/": StoreBackend(namespace=lambda _rt: ("sql-ops", "team-memory")),
        },
    )

    agent = create_deep_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        backend=backend,
        store=store,
        checkpointer=checkpointer,
        skills=["/skills/"],
        memory=["/memories/AGENTS.md"],
        permissions=[
            FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
        ],
        system_prompt=(
            "You are a PostgreSQL Optimization & Ops Assistant.\n"
            "When a task matches a skill listed in your Available Skills, ALWAYS call `read_file` "
            "on its `SKILL.md` path first to follow its exact playbook.\n"
            "Obey all conventions loaded from `/memories/AGENTS.md`."
        ),
    )

    # --- Session 1: Save persistent DDL preference into /memories/AGENTS.md ---
    print("--- Session 1 (thread_id=sql-ops-t1): Persist Team Rule to /memories/AGENTS.md ---")
    ans1 = run_and_trace(
        agent,
        (
            "Save this permanent team database rule to `/memories/AGENTS.md`: "
            "'All PostgreSQL index migrations MUST use CREATE INDEX CONCURRENTLY and include "
            "a matching DROP INDEX CONCURRENTLY rollback statement.'"
        ),
        thread_id="sql-ops-t1",
    )
    print(f"Session 1 Reply: {ans1}\n")

    # --- Session 2: Fresh thread_id! MemoryMiddleware auto-loads AGENTS.md + Skills progressive disclosure ---
    print("--- Session 2 (NEW thread_id=sql-ops-t2): Progressive Skill + Auto-Loaded Memory ---")
    ans2 = run_and_trace(
        agent,
        (
            "We have a slow query on `orders` filtering `WHERE tenant_id = $1 AND status = 'pending'` "
            "and sorting `ORDER BY created_at DESC` (only 3% of rows are 'pending'). "
            "Design the optimal PostgreSQL index migration."
        ),
        thread_id="sql-ops-t2",
    )
    print(f"\nSession 2 Reply:\n{ans2}")


if __name__ == "__main__":
    main()
