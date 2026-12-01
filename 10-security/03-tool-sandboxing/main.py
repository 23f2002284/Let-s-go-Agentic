# WHY THIS FILE EXISTS:
# Phase 5.6.3 — Hardened Subprocess Tool Sandboxing (Allowlist + Resource Caps).
# Upgrades Phase 5.5.2's blocklist sandbox into a true allowlist-only AST gate
# (blocking __dunder__ attribute escapes and non-allowlisted imports), runs in
# isolated python -I with stripped env, timeout, and tracemalloc memory cap.

from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ALLOWED_MODULES = {"math", "json", "statistics", "datetime", "collections", "itertools"}
BLOCKED_CALLS = {"open", "eval", "exec", "__import__", "compile", "input", "getattr", "setattr"}
TIMEOUT_S = 2.0
MAX_ALLOC_BYTES = 16 * 1024 * 1024  # 16 MiB tracemalloc cap inside child process


@dataclass(frozen=True)
class SandboxResult:
    """Structured result from sandboxed subprocess execution."""

    ok: bool
    output: str
    blocked_reason: str | None = None


def validate_ast_allowlist(code: str) -> None:
    """Enforce a strict allowlist on imports and block dunder attribute escapes."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise ValueError(f"SyntaxError: {exc}") from exc

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                pkg = alias.name.split(".")[0]
                if pkg not in ALLOWED_MODULES:
                    raise ValueError(f"Module '{pkg}' not in allowlist {sorted(ALLOWED_MODULES)}")
        elif isinstance(node, ast.ImportFrom):
            pkg = (node.module or "").split(".")[0]
            if pkg not in ALLOWED_MODULES:
                raise ValueError(f"Module '{pkg}' not in allowlist {sorted(ALLOWED_MODULES)}")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise ValueError(f"Dunder attribute access '.{node.attr}' is forbidden")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BLOCKED_CALLS:
                raise ValueError(f"Builtin call '{node.func.id}()' is forbidden")


def run_hardened_sandbox(code: str) -> SandboxResult:
    """Run validated Python code inside an isolated subprocess with memory & time limits."""
    try:
        validate_ast_allowlist(code)
    except ValueError as exc:
        return SandboxResult(ok=False, output="", blocked_reason=str(exc))

    harness = (
        "import sys, tracemalloc\n"
        f"sys.setrecursionlimit(200)\n"
        "tracemalloc.start()\n"
        f"{code}\n"
        "_, peak = tracemalloc.get_traced_memory()\n"
        f"if peak > {MAX_ALLOC_BYTES}:\n"
        f"    raise MemoryError(f'Peak memory {{peak}} exceeded {MAX_ALLOC_BYTES} bytes')\n"
    )
    safe_env = {"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}

    with tempfile.TemporaryDirectory() as tmpdir:
        script = Path(tmpdir) / "run.py"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script)],
                cwd=tmpdir,
                env=safe_env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_S,
            )
        except subprocess.TimeoutExpired:
            return SandboxResult(ok=False, output="", blocked_reason=f"Timeout after {TIMEOUT_S}s")

    if proc.returncode != 0:
        return SandboxResult(
            ok=False,
            output=proc.stdout.strip(),
            blocked_reason=proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "Non-zero exit",
        )
    return SandboxResult(ok=True, output=proc.stdout.strip())


def main() -> None:
    tests = [
        ("1. Allowed Math", "import math, statistics\nprint(statistics.mean([10, 20, 30]), round(math.pi, 4))"),
        ("2. Non-Allowlisted Import (importlib)", "import importlib\nprint(importlib.import_module('os'))"),
        ("3. Dunder Escape (__subclasses__)", "print(().__class__.__base__.__subclasses__())"),
        ("4. Infinite Loop Timeout", "while True:\n    pass"),
        ("5. Memory Spike (>16 MiB)", "x = [i for i in range(2_000_000)]\nprint(len(x))"),
    ]

    print("=== Phase 5.6.3: Hardened Allowlist Sandbox Verification ===")
    results = {}
    for label, snippet in tests:
        res = run_hardened_sandbox(snippet)
        results[label] = res
        print(f"  {label:<36} -> ok={str(res.ok):<5} | out={res.output or '-'} | reason={res.blocked_reason or '-'}")

    assert results["1. Allowed Math"].ok
    assert not results["2. Non-Allowlisted Import (importlib)"].ok
    assert not results["3. Dunder Escape (__subclasses__)"].ok
    assert not results["4. Infinite Loop Timeout"].ok
    assert not results["5. Memory Spike (>16 MiB)"].ok
    print("\nAll 5 hardened sandbox checks PASSED.")


if __name__ == "__main__":
    main()
