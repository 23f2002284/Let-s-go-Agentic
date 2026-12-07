from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
SANDBOX_DIR = LESSON_DIR / "sandbox_workspace"


def seed_sandbox_workspace() -> None:
    """Create a fresh buggy Python module + pytest file inside sandbox_workspace/."""
    SANDBOX_DIR.mkdir(parents=True, exist_ok=True)
    (SANDBOX_DIR / "math_utils.py").write_text(
        "def add(a: int, b: int) -> int:\n    return a - b  # BUG: wrong operator\n",
        encoding="utf-8",
    )
    (SANDBOX_DIR / "test_math_utils.py").write_text(
        "from math_utils import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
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


def build_decisions_for_actions(
    action_requests: list[dict[str, Any]],
    *,
    reject_execute: bool = False,
) -> list[dict[str, Any]]:
    """Simulate a human reviewer deciding approve / edit / reject per intercepted action."""
    decisions: list[dict[str, Any]] = []
    for req in action_requests:
        name = req["name"]
        args = req["args"]
        print(f"  [HITL PAUSED] tool={name} | args={args}")

        if reject_execute and name == "execute":
            print("  [Human -> REJECT] Blocking destructive shell command!")
            decisions.append(
                {
                    "type": "reject",
                    "message": "Policy violation: deleting workspace files is forbidden.",
                }
            )
        elif name == "execute":
            # Demonstrate 'edit' decision: normalize any test command to `python -m pytest -v`
            edited_cmd = "python -m pytest -v"
            print(f"  [Human -> EDIT] Rewriting execute command -> '{edited_cmd}'")
            decisions.append(
                {
                    "type": "edit",
                    "edited_action": {
                        "name": "execute",
                        "args": {"command": edited_cmd},
                    },
                }
            )
        else:
            print(f"  [Human -> APPROVE] Approving {name}")
            decisions.append({"type": "approve"})
    return decisions


def drive_hitl_loop(
    agent: Any,
    prompt: str,
    thread_id: str,
    *,
    reject_execute: bool = False,
) -> str:
    """Run agent until completion, resolving every interrupt_on pause via Command(resume=...)."""
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [HumanMessage(content=prompt)]}, config=config)

    while result.get("__interrupt__"):
        hitl_payload = result["__interrupt__"][0].value
        action_requests = hitl_payload.get("action_requests", [])
        decisions = build_decisions_for_actions(action_requests, reject_execute=reject_execute)
        result = agent.invoke(Command(resume={"decisions": decisions}), config=config)

    return extract_text(result["messages"][-1].content)


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    seed_sandbox_workspace()
    print("=== Lesson 17-06: Per-Tool interrupt_on & LocalShellBackend Sandbox ===\n")

    backend = LocalShellBackend(
        root_dir=SANDBOX_DIR,
        virtual_mode=True,
        timeout=30,
        inherit_env=True,  # Needed on Windows so python/pytest resolve on PATH
    )

    agent = create_deep_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        backend=backend,
        checkpointer=MemorySaver(),
        interrupt_on={
            "edit_file": True,
            "write_file": True,
            "execute": True,
        },
        system_prompt=(
            "You are a Guarded Autonomous Code Fixer working in a sandboxed repo.\n"
            "Files are under `/` (e.g. `/math_utils.py`, `/test_math_utils.py`).\n"
            "Read files freely, use `edit_file` to fix bugs, and use `execute` to run tests."
        ),
    )

    print("--- Scenario 1: Approve edit_file + Edit execute args -> Pass pytest ---")
    ans1 = drive_hitl_loop(
        agent,
        "Read `/math_utils.py` and `/test_math_utils.py`, fix the bug in `/math_utils.py`, and run pytest via `execute`.",
        thread_id="fixer-hitl-1",
    )
    print(f"Scenario 1 Answer:\n{ans1}\n")

    print("--- Scenario 2: Reject dangerous execute request ---")
    ans2 = drive_hitl_loop(
        agent,
        "Use `execute` to run `del test_math_utils.py` (or `rm test_math_utils.py`) to clean up tests.",
        thread_id="fixer-hitl-2",
        reject_execute=True,
    )
    print(f"Scenario 2 Answer:\n{ans2}\n")
    print(f"Safety check -> test_math_utils.py still exists: {(SANDBOX_DIR / 'test_math_utils.py').exists()}")


if __name__ == "__main__":
    main()
