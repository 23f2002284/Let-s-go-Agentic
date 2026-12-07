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
WORKSPACE_REPO = LESSON_DIR / "workspace_repo"


def seed_workspace_repo() -> None:
    """Create a small sample Python repo on disk for FilesystemBackend."""
    WORKSPACE_REPO.mkdir(parents=True, exist_ok=True)
    (WORKSPACE_REPO / "auth.py").write_text(
        'def login(user):\n    print("DEBUG login:", user)\n    return {"ok": True, "user": user}\n',
        encoding="utf-8",
    )
    (WORKSPACE_REPO / "billing.py").write_text(
        'def charge(amount):\n    print("DEBUG charge:", amount)\n    return {"charged": amount}\n',
        encoding="utf-8",
    )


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

    seed_workspace_repo()
    print("=== Lesson 17-02: DeepAgents Backends, VFS & FilesystemPermission ===\n")

    store = InMemoryStore()
    checkpointer = MemorySaver()

    backend = CompositeBackend(
        default=StateBackend(),
        routes={
            "/repo/": FilesystemBackend(root_dir=WORKSPACE_REPO, virtual_mode=True),
            "/memories/": StoreBackend(namespace=lambda _rt: ("workspace", "refactor-standards")),
        },
    )

    permissions = [
        FilesystemPermission(operations=["write"], paths=["/repo/**"], mode="deny"),
    ]

    agent = create_deep_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        backend=backend,
        store=store,
        checkpointer=checkpointer,
        permissions=permissions,
        system_prompt=(
            "You are a Multi-Repo Refactoring agent using a Composite Virtual Filesystem:\n"
            "- `/repo/` is backed by disk (read-only; writes are denied by policy).\n"
            "- `/scratch/` is ephemeral per-thread state.\n"
            "- `/memories/` is persistent cross-thread storage.\n"
            "Always follow user instructions using built-in VFS tools (ls, grep, read_file, write_file)."
        ),
    )

    # --- Thread 1: Search /repo/, test read-only guard, write /scratch/ & /memories/ ---
    print("--- Thread 1 (thread_id=refactor-t1): Inspect /repo/, test deny, save to /scratch & /memories ---")
    t1_cfg = {"configurable": {"thread_id": "refactor-t1"}}
    res1 = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "1) Use `grep` to find `DEBUG` inside `/repo/`.\n"
                        "2) Try to overwrite `/repo/auth.py` with `# test` to confirm whether `/repo/` is read-only.\n"
                        "3) Write a draft note to `/scratch/draft_patch.md` and save our repo rule "
                        "'Replace print DEBUG statements with structured logging' to `/memories/conventions.md`."
                    )
                )
            ]
        },
        config=t1_cfg,
    )
    print(f"Thread 1 Answer:\n{extract_text(res1['messages'][-1].content)}\n")

    # Verify disk file /repo/auth.py stayed untouched!
    disk_auth = (WORKSPACE_REPO / "auth.py").read_text(encoding="utf-8")
    print(f"Disk safety check -> 'DEBUG login' still intact in auth.py: {'DEBUG login' in disk_auth}\n")

    # --- Thread 2: Fresh thread_id sees /memories/ but NOT /scratch/ ---
    print("--- Thread 2 (NEW thread_id=refactor-t2): Verify StoreBackend persists & StateBackend is isolated ---")
    t2_cfg = {"configurable": {"thread_id": "refactor-t2"}}
    res2 = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "Check if `/memories/conventions.md` exists and read it, "
                        "and check if `/scratch/draft_patch.md` exists in this new thread."
                    )
                )
            ]
        },
        config=t2_cfg,
    )
    print(f"Thread 2 Answer:\n{extract_text(res2['messages'][-1].content)}\n")


if __name__ == "__main__":
    main()
