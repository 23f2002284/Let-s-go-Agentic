"""Pytest harness for the ClaimFlow Desk LangGraph Architecture Track.

Loads GEMINI_API_KEY from the repository root .env file and dynamically binds
the Python package name ``claimflow`` to whatever directory is named by
``CLAIMFLOW_TARGET`` (relative to ``langgraph-architecture-track/``).

Examples (Windows PowerShell):
    # Test your live evolving code in app/ (default):
    pytest langgraph-architecture-track/modules/00-linear-stategraph/test_v0.py -v

    # Test a verified reference snapshot:
    $env:CLAIMFLOW_TARGET = "solutions/v3"
    pytest langgraph-architecture-track/modules/03-send-fanout/test_v3.py -v
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

TRACK_ROOT = Path(__file__).resolve().parent
REPO_ROOT = TRACK_ROOT.parent
load_dotenv(REPO_ROOT / ".env")


def bind_claimflow_package(target: str | None = None) -> Path:
    """Bind ``sys.modules['claimflow']`` to ``TRACK_ROOT / target``."""
    selected = target or os.environ.get("CLAIMFLOW_TARGET", "app")
    target_dir = (TRACK_ROOT / selected).resolve()
    if not target_dir.is_dir():
        raise RuntimeError(
            f"CLAIMFLOW_TARGET directory not found: {target_dir} "
            f"(from CLAIMFLOW_TARGET={selected!r})"
        )

    for name in [k for k in sys.modules if k == "claimflow" or k.startswith("claimflow.")]:
        del sys.modules[name]

    init_file = target_dir / "__init__.py"
    spec = importlib.util.spec_from_file_location(
        "claimflow",
        init_file if init_file.exists() else None,
        submodule_search_locations=[str(target_dir)],
    )
    if spec is None:
        raise RuntimeError(f"Could not create module spec for {target_dir}")

    pkg = importlib.util.module_from_spec(spec)
    sys.modules["claimflow"] = pkg
    if init_file.exists() and spec.loader is not None:
        spec.loader.exec_module(pkg)
    return target_dir


CLAIMFLOW_DIR = bind_claimflow_package()
