from __future__ import annotations

import operator
import os
import time
from pathlib import Path
from typing import Annotated, Any, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
REPO_ROOT = Path(__file__).resolve().parents[2]

TARGET_RELATIVE_PATHS = [
    "04-production-and-control/01-human-in-the-loop/main.py",
    "09-real-tools/02-code-execution-tool/main.py",
    "10-security/01-prompt-injection/main.py",
    "10-security/03-tool-sandboxing/main.py",
]


class FileAudit(BaseModel):
    """Structured per-file security & reliability audit emitted by each worker."""

    severity: Literal["LOW", "MEDIUM", "HIGH"]
    primary_pattern: str = Field(description="Main agentic/security pattern implemented in the file.")
    strength: str = Field(description="One notable good practice observed.")
    risk_or_gap: str = Field(description="One concrete security or reliability gap/limitation.")


class AuditWorkerInput(TypedDict):
    """Isolated per-worker payload passed via Send('audit_file', ...)."""

    file_path: str
    code: str


class AuditorState(TypedDict):
    """Root graph state using operator.add reducer to merge parallel Send worker outputs."""

    target_files: list[str]
    findings: Annotated[list[dict[str, Any]], operator.add]
    final_report: str


def discover_files(state: AuditorState) -> dict:
    """Node 1 (Map Prep): Verify target files exist on disk and pass their paths forward."""
    discovered = []
    for rel in TARGET_RELATIVE_PATHS:
        full_path = REPO_ROOT / rel
        if full_path.exists():
            discovered.append(rel)
    print(f"[Node: discover_files] Discovered {len(discovered)} Python files for parallel audit.")
    return {"target_files": discovered}


def fan_out_audits(state: AuditorState) -> list[Send] | str:
    """Conditional edge returning dynamic Send(...) tasks (1 per discovered file)."""
    files = state.get("target_files", [])
    if not files:
        print("[Router: fan_out_audits] 0 files found -> jumping straight to reduce_report.")
        return "reduce_report"

    sends: list[Send] = []
    for rel in files:
        code = (REPO_ROOT / rel).read_text(encoding="utf-8")[:12000]
        sends.append(Send("audit_file", {"file_path": rel, "code": code}))

    print(f"[Router: fan_out_audits] Dispatching N={len(sends)} parallel Send('audit_file', ...) workers.")
    return sends


def audit_file(worker_input: AuditWorkerInput) -> dict:
    """Worker Node: Audits ONE file in isolation and appends its finding via reducer."""
    rel_path = worker_input["file_path"]
    t0 = time.perf_counter()
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(FileAudit)
    audit = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a senior AppSec & Agent Reliability auditor. "
                    "Inspect the Python file and return a concise, accurate FileAudit."
                )
            ),
            HumanMessage(content=f"File: {rel_path}\n\n```python\n{worker_input['code']}\n```"),
        ]
    )
    elapsed = time.perf_counter() - t0
    print(f"  [Worker: audit_file] {rel_path} -> severity={audit.severity} ({elapsed:.2f}s)")
    return {
        "findings": [
            {
                "file": rel_path,
                "severity": audit.severity,
                "pattern": audit.primary_pattern,
                "strength": audit.strength,
                "risk_or_gap": audit.risk_or_gap,
            }
        ]
    }


def reduce_report(state: AuditorState) -> dict:
    """Node 3 (Reduce): Runs after ALL Send workers finish, synthesizing all findings."""
    findings = state.get("findings", [])
    severity_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    ordered = sorted(findings, key=lambda f: severity_rank.get(f["severity"], 9))

    lines = [f"Codebase Audit Complete ({len(ordered)} files analyzed):", ""]
    for item in ordered:
        lines.append(f"- [{item['severity']}] `{item['file']}` — {item['pattern']}")
        lines.append(f"    + Strength: {item['strength']}")
        lines.append(f"    ! Gap:      {item['risk_or_gap']}")

    report = "\n".join(lines)
    print("\n[Node: reduce_report] Merged all parallel worker findings:")
    print(report)
    return {"final_report": report}


def build_map_reduce_graph():
    """Compile the dynamic Send Map-Reduce codebase auditor."""
    graph = StateGraph(AuditorState)
    graph.add_node("discover_files", discover_files)
    graph.add_node("audit_file", audit_file)
    graph.add_node("reduce_report", reduce_report)

    graph.add_edge(START, "discover_files")
    graph.add_conditional_edges(
        "discover_files",
        fan_out_audits,
        ["audit_file", "reduce_report"],
    )
    graph.add_edge("audit_file", "reduce_report")
    graph.add_edge("reduce_report", END)
    return graph.compile()


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 16-01: Dynamic Map-Reduce with Send(...) ===\n")
    app = build_map_reduce_graph()
    t0 = time.perf_counter()
    result = app.invoke(
        {"target_files": [], "findings": [], "final_report": ""},
        config={"max_concurrency": 4},
    )
    print(f"\nTotal wall-clock time for {len(result['findings'])} parallel audits: {time.perf_counter() - t0:.2f}s")


if __name__ == "__main__":
    main()
