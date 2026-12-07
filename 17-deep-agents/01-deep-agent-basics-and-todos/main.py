from __future__ import annotations

import os
from typing import Any

from deepagents import create_deep_agent
from dotenv import load_dotenv
from langchain.agents.middleware import TodoListMiddleware
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

LEGACY_MODULES = {
    "auth_legacy.py": {"framework": "Flask-Login", "pydantic": "v1", "migrated": False},
    "orders_api.py": {"framework": "Flask Blueprint", "pydantic": "v1", "migrated": False},
    "config_loader.py": {"framework": "os.environ dict", "pydantic": "v1", "migrated": False},
}


@tool
def audit_legacy_module(module_name: str) -> str:
    """Inspect a Python module's current framework and Pydantic version before migrating."""
    info = LEGACY_MODULES.get(module_name)
    if not info:
        return f"Module '{module_name}' not found. Available: {list(LEGACY_MODULES.keys())}"
    return f"{module_name}: framework={info['framework']}, pydantic={info['pydantic']}, migrated={info['migrated']}"


@tool
def apply_migration_patch(module_name: str) -> str:
    """Migrate a module from Flask/Pydantic v1 to FastAPI/Pydantic v2."""
    info = LEGACY_MODULES.get(module_name)
    if not info:
        return f"Module '{module_name}' not found."
    info["framework"] = "FastAPI Router"
    info["pydantic"] = "v2"
    info["migrated"] = True
    return f"MIGRATED {module_name} -> FastAPI + Pydantic v2."


@tool
def run_smoke_tests() -> str:
    """Verify all modules are migrated to FastAPI/Pydantic v2."""
    unmigrated = [name for name, meta in LEGACY_MODULES.items() if not meta["migrated"]]
    if unmigrated:
        return f"TESTS_FAILED: unmigrated modules remaining -> {unmigrated}"
    return "TESTS_PASSED: All 3 modules pass FastAPI + Pydantic v2 smoke checks."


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


def print_todos(label: str, todos: list[dict[str, Any]]) -> None:
    print(f"  [{label}] ({len(todos)} items):")
    for idx, item in enumerate(todos, start=1):
        status = item.get("status", "?")
        content = item.get("content", "")
        print(f"    {idx}. [{status}] {content}")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 17-01: DeepAgents Basics & TodoListMiddleware (write_todos) ===\n")

    agent = create_deep_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        tools=[audit_legacy_module, apply_migration_patch, run_smoke_tests],
        middleware=[TodoListMiddleware()],
        system_prompt=(
            "You are a Staff Repo Migration Planner.\n"
            "Workflow:\n"
            "1. FIRST call `write_todos` to create a structured migration plan covering "
            "auth_legacy.py, orders_api.py, config_loader.py, and final smoke tests.\n"
            "2. As you audit and migrate each module, update `write_todos` statuses "
            "(in_progress -> completed).\n"
            "3. Run `run_smoke_tests` at the end and mark every todo 'completed' before summarizing."
        ),
    )

    prompt = (
        "Migrate all 3 legacy modules (`auth_legacy.py`, `orders_api.py`, `config_loader.py`) "
        "to FastAPI + Pydantic v2 and verify with `run_smoke_tests`."
    )

    last_todos: list[dict[str, Any]] = []
    final_messages: list[Any] = []
    todo_snapshots = 0

    for update in agent.stream({"messages": [HumanMessage(content=prompt)]}, stream_mode="updates"):
        for node_name, delta in update.items():
            if not isinstance(delta, dict):
                continue
            if "todos" in delta and delta["todos"] != last_todos:
                todo_snapshots += 1
                last_todos = delta["todos"]
                print_todos(f"Todo Update #{todo_snapshots} via {node_name}", last_todos)
            if "messages" in delta:
                final_messages.extend(delta["messages"])

    print(f"\nObserved {todo_snapshots} live write_todos updates.")
    if final_messages:
        print(f"\nFinal Agent Summary:\n{extract_text(final_messages[-1].content)}")


if __name__ == "__main__":
    main()
