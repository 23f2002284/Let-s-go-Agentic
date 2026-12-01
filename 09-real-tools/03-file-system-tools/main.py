# WHY THIS FILE EXISTS:
# Phase 5.5.3 — Safe Sandboxed File System Tools.
# Exposes list, read, write, and text-search @tools locked strictly inside a
# workspace/ sandbox root using Path.resolve().is_relative_to(), extension
# allowlists, and max byte caps, preventing ../../.env path traversal.

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
SANDBOX_ROOT = (Path(__file__).resolve().parent / "workspace").resolve()
ALLOWED_EXTENSIONS = {".txt", ".md", ".json"}
MAX_FILE_BYTES = 16_384


def _resolve_safe_path(relative_path: str, must_exist: bool = True) -> Path:
    """Resolve a relative path strictly inside SANDBOX_ROOT, failing loudly on escapes."""
    cleaned = relative_path.strip()
    if not cleaned:
        raise ValueError("Path must be non-empty.")

    candidate = (SANDBOX_ROOT / cleaned).resolve()
    if not candidate.is_relative_to(SANDBOX_ROOT):
        raise ValueError(f"Access denied: '{relative_path}' escapes sandbox root.")
    if candidate != SANDBOX_ROOT and candidate.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported extension '{candidate.suffix}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}"
        )
    if must_exist and not candidate.exists():
        raise FileNotFoundError(f"File not found inside workspace: '{relative_path}'")
    return candidate


@tool
def list_workspace_files() -> str:
    """List all allowed files inside the safe workspace directory."""
    SANDBOX_ROOT.mkdir(parents=True, exist_ok=True)
    files = [
        str(p.relative_to(SANDBOX_ROOT)).replace("\\", "/")
        for p in sorted(SANDBOX_ROOT.rglob("*"))
        if p.is_file() and p.suffix.lower() in ALLOWED_EXTENSIONS
    ]
    return "\n".join(files) if files else "(workspace is empty)"


@tool
def read_workspace_file(relative_path: str) -> str:
    """Read a UTF-8 text file (.txt, .md, .json) from inside the safe workspace."""
    path = _resolve_safe_path(relative_path, must_exist=True)
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"File '{relative_path}' exceeds {MAX_FILE_BYTES} bytes limit.")
    return path.read_text(encoding="utf-8")


@tool
def write_workspace_note(relative_path: str, content: str) -> str:
    """Write or overwrite a UTF-8 note (.txt, .md, .json) inside the safe workspace."""
    if len(content.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValueError(f"Content exceeds {MAX_FILE_BYTES} bytes limit.")
    path = _resolve_safe_path(relative_path, must_exist=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} chars to '{relative_path}'."


@tool
def search_workspace_text(keyword: str) -> str:
    """Case-insensitive keyword search across all workspace text files."""
    needle = keyword.strip().lower()
    if not needle:
        raise ValueError("Search keyword must be non-empty.")

    matches: list[str] = []
    for path in sorted(SANDBOX_ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if needle in line.lower():
                rel = str(path.relative_to(SANDBOX_ROOT)).replace("\\", "/")
                matches.append(f"{rel}:{lineno}: {line.strip()}")
    return "\n".join(matches[:20]) if matches else f"No matches for '{keyword}'."


def seed_workspace() -> None:
    """Create initial sample workspace files for testing."""
    SANDBOX_ROOT.mkdir(parents=True, exist_ok=True)
    (SANDBOX_ROOT / "roadmap.md").write_text(
        "# Q1 Agent Priorities\n- Ship structured logging\n- Harden sandbox file tools\n- Launch MCP server\n",
        encoding="utf-8",
    )
    (SANDBOX_ROOT / "incidents.txt").write_text(
        "INC-104: Webhook timeout spiked to 7.2s on eu-west-1.\nINC-105: Key rotation grace period verified at 24h.\n",
        encoding="utf-8",
    )


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    seed_workspace()

    print("=== Part 1: Path Traversal & Extension Guard Checks ===")
    for bad in ("../../.env", "evil.py", "C:/Windows/System32/drivers/etc/hosts"):
        try:
            read_workspace_file.invoke({"relative_path": bad})
        except ValueError as exc:
            print(f"Blocked '{bad}': {exc}")

    print("\n=== Part 2: Agent Reading, Searching & Writing Inside Sandbox ===")
    tools = [list_workspace_files, read_workspace_file, write_workspace_note, search_workspace_text]
    tools_by_name = {t.name: t for t in tools}
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0).bind_tools(tools)

    messages: list = [
        SystemMessage(content="Use workspace tools to inspect files and save a concise summary to 'summary.md'."),
        HumanMessage(content="List the workspace files, read both of them, and write a 3-bullet executive note to summary.md."),
    ]
    for _ in range(5):
        ai_msg = llm.invoke(messages)
        messages.append(ai_msg)
        if not isinstance(ai_msg, AIMessage) or not ai_msg.tool_calls:
            print(f"A: {ai_msg.content}")
            break
        for call in ai_msg.tool_calls:
            out = tools_by_name[call["name"]].invoke(call["args"])
            print(f"  -> {call['name']}({call['args']})")
            messages.append(ToolMessage(content=str(out), tool_call_id=call["id"]))

    summary_path = SANDBOX_ROOT / "summary.md"
    assert summary_path.exists(), "Expected agent to write workspace/summary.md"
    print(f"\nVerified saved file (workspace/summary.md):\n{summary_path.read_text(encoding='utf-8')}")


if __name__ == "__main__":
    main()
