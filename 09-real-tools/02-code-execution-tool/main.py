# WHY THIS FILE EXISTS:
# Phase 5.5.2 — Safe Sandboxed Python Code Execution Tool.
# Executes LLM-generated Python inside an isolated subprocess with a strict
# timeout, stripped environment variables (protecting API keys in .env),
# AST import/builtin guardrails, and output truncation.

from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
EXEC_TIMEOUT_S = 3.0
MAX_OUTPUT_CHARS = 1500
BLOCKED_MODULES = {"os", "subprocess", "socket", "shutil", "pathlib", "ctypes", "urllib", "httpx", "requests"}
BLOCKED_CALLS = {"open", "eval", "exec", "__import__", "compile", "input"}


def check_code_safety(code: str) -> None:
    """Reject obviously dangerous imports/builtins via AST before spawning subprocess."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise ValueError(f"SyntaxError in Python code: {exc}") from exc

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in BLOCKED_MODULES:
                    raise ValueError(f"Blocked import: '{root_pkg}' is not permitted.")
        elif isinstance(node, ast.ImportFrom):
            root_pkg = (node.module or "").split(".")[0]
            if root_pkg in BLOCKED_MODULES:
                raise ValueError(f"Blocked import: '{root_pkg}' is not permitted.")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                raise ValueError(f"Blocked builtin call: '{node.func.id}()' is not permitted.")


@tool
def execute_python_safely(code: str) -> str:
    """Execute short Python calculation/data-processing snippets in an isolated sandbox.

    Allowed: math, json, statistics, datetime, collections, itertools, pure Python logic.
    Blocked: filesystem access, network calls, os/subprocess, infinite loops (3s timeout).

    Args:
        code: Valid Python 3 source code that prints its final result to stdout.

    Returns:
        Captured stdout/stderr (truncated to 1500 chars) or a clear error message.
    """
    if not code or not code.strip():
        raise ValueError("Code must be non-empty.")

    check_code_safety(code)

    # Run inside a fresh temp dir with a minimal environment (no GEMINI_API_KEY!).
    safe_env = {"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = Path(tmpdir) / "snippet.py"
        script_path.write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script_path)],
                cwd=tmpdir,
                env=safe_env,
                capture_output=True,
                text=True,
                timeout=EXEC_TIMEOUT_S,
            )
        except subprocess.TimeoutExpired:
            return f"ExecutionError: timed out after {EXEC_TIMEOUT_S}s."

    combined = (proc.stdout or "") + (f"\n[stderr]\n{proc.stderr}" if proc.stderr else "")
    combined = combined.strip() or "(no stdout output)"
    if len(combined) > MAX_OUTPUT_CHARS:
        combined = combined[:MAX_OUTPUT_CHARS] + "\n...[truncated]"
    if proc.returncode != 0:
        return f"ExitCode {proc.returncode}:\n{combined}"
    return combined


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    print("=== Part 1: Direct Sandbox Guardrail Checks ===")
    # 1. Safe computation
    print("Safe math:", execute_python_safely.invoke({"code": "import math\nprint(round(math.factorial(12) / 1e6, 3))"}))
    # 2. Blocked import attempt
    try:
        execute_python_safely.invoke({"code": "import os\nprint(os.environ)"})
    except ValueError as exc:
        print(f"Blocked secret exfil: {exc}")
    # 3. Infinite loop timeout
    print("Timeout guard:", execute_python_safely.invoke({"code": "while True:\n    pass"}))

    print("\n=== Part 2: Agent Using execute_python_safely ===")
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).bind_tools([execute_python_safely])

    question = "Use execute_python_safely to compute the compound growth of $10,000 at 8.5% annually for 12 years."
    ai_msg = llm.invoke(
        [
            SystemMessage(content="Always use execute_python_safely for numerical calculations."),
            HumanMessage(content=question),
        ]
    )
    if ai_msg.tool_calls:
        call = ai_msg.tool_calls[0]
        tool_out = execute_python_safely.invoke(call["args"])
        print(f"Code executed:\n{call['args'].get('code', '')}\nResult: {tool_out}")
        final = llm.invoke(
            [
                HumanMessage(content=question),
                ai_msg,
                ToolMessage(content=tool_out, tool_call_id=call["id"]),
            ]
        )
        print(f"A: {final.content}")


if __name__ == "__main__":
    main()
