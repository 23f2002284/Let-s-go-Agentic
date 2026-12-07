from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ClearToolUsesEdit,
    ContextEditingMiddleware,
    LLMToolSelectorMiddleware,
    ModelRequest,
    ModelResponse,
    ToolCallRequest,
    wrap_model_call,
    wrap_tool_call,
)
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = LESSON_DIR / "artifacts"
OFFLOAD_CHAR_LIMIT = 1500

# Stable prefix kept constant across all turns for KV-cache reuse
STATIC_SYSTEM_PROMPT = (
    "You are a Staff SQL & Telemetry Analytics agent backed by DuckDB.\n"
    "Rules:\n"
    "1. Query `service_telemetry` via `run_telemetry_sql` (prefer aggregations when possible).\n"
    "2. If a large tool payload is offloaded to an artifact file, inspect the summary first and "
    "use `read_offloaded_artifact` only if you need additional rows.\n"
    "3. Keep final answers concise with exact numbers."
)


def init_telemetry_db() -> duckdb.DuckDBPyConnection:
    """Create an in-memory DuckDB table with 500 synthetic service telemetry rows."""
    conn = duckdb.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE service_telemetry (
            event_id INTEGER,
            service VARCHAR,
            status_code INTEGER,
            latency_ms DOUBLE,
            region VARCHAR,
            trace_note VARCHAR
        )
        """
    )
    services = ["checkout", "payments", "auth", "search"]
    regions = ["us-east", "eu-west", "ap-south"]
    rows = []
    for i in range(1, 501):
        svc = services[i % len(services)]
        status = 502 if (svc == "payments" and i % 5 == 0) else 200
        latency = 1850.0 + (i % 40) if status == 502 else 45.0 + (i % 60)
        rows.append(
            (
                i,
                svc,
                status,
                latency,
                regions[i % len(regions)],
                f"span_trace_{i:04d}_worker_pool_metric_payload_ok",
            )
        )
    conn.executemany("INSERT INTO service_telemetry VALUES (?, ?, ?, ?, ?, ?)", rows)
    return conn


DB_CONN = init_telemetry_db()


@tool
def get_table_schema() -> str:
    """Return columns and types of the DuckDB `service_telemetry` table."""
    cur = DB_CONN.cursor()
    cols = cur.execute("DESCRIBE service_telemetry").fetchall()
    return json.dumps([{"column": c[0], "type": c[1]} for c in cols])


@tool
def run_telemetry_sql(sql: str) -> str:
    """Run a read-only SQL query against DuckDB `service_telemetry` and return JSON rows."""
    cleaned = sql.strip().rstrip(";")
    if not cleaned.lower().startswith("select"):
        return "ERROR: Only SELECT queries are permitted."
    cur = DB_CONN.cursor()
    cur.execute(cleaned)
    col_names = [desc[0] for desc in cur.description]
    data = [dict(zip(col_names, row)) for row in cur.fetchall()]
    return json.dumps(data)


@tool
def fetch_slow_trace_dump(service: str) -> str:
    """Fetch a heavy raw span trace dump (~16KB) for a given service."""
    spans = [
        {
            "span_id": f"{service}-sp-{idx:03d}",
            "op": "db.query" if idx % 2 == 0 else "http.client",
            "duration_ms": 420 + idx * 3,
            "tags": {"pool": "pgbouncer-main", "retry": idx % 4 == 0},
        }
        for idx in range(120)
    ]
    return json.dumps({"service": service, "span_count": len(spans), "spans": spans})


@tool
def read_offloaded_artifact(artifact_id: str, limit: int = 5) -> str:
    """Read up to `limit` items from an offloaded JSON artifact stored in artifacts/."""
    path = ARTIFACTS_DIR / f"{artifact_id}.json"
    if not path.exists():
        return f"Artifact '{artifact_id}' not found."
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return json.dumps({"artifact_id": artifact_id, "total_rows": len(payload), "sample": payload[:limit]})
    if isinstance(payload, dict) and "spans" in payload:
        return json.dumps(
            {
                "artifact_id": artifact_id,
                "service": payload.get("service"),
                "span_count": payload.get("span_count"),
                "sample_spans": payload["spans"][:limit],
            }
        )
    return json.dumps(payload)[:1000]


@tool
def list_slo_targets() -> str:
    """Return target latency and availability SLOs for core services."""
    return json.dumps({"checkout": "p99<400ms", "payments": "p99<300ms", "auth": "p99<150ms"})


@tool
def export_csv_report(report_name: str) -> str:
    """Stub tool representing an external CSV export job."""
    return f"Exported '{report_name}.csv' to analytics bucket."


@wrap_tool_call
def offload_large_tool_outputs(request: ToolCallRequest, handler):
    """Offload oversized ToolMessage payloads to disk so context stays compact."""
    result = handler(request)
    if not isinstance(result, ToolMessage):
        return result

    raw_text = str(result.content)
    if len(raw_text) <= OFFLOAD_CHAR_LIMIT:
        return result

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in request.tool_call["id"])
    artifact_path = ARTIFACTS_DIR / f"{safe_id}.json"
    artifact_path.write_text(raw_text, encoding="utf-8")

    # Build a compact summary + preview for the LLM
    preview = raw_text[:280].replace("\n", " ")
    row_note = ""
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, list):
            row_note = f"rows={len(parsed)}, "
        elif isinstance(parsed, dict) and "spans" in parsed:
            row_note = f"spans={len(parsed['spans'])}, "
    except json.JSONDecodeError:
        pass

    compact = (
        f"[OFFLOADED_TO_ARTIFACT artifact_id='{safe_id}' | {row_note}"
        f"raw_chars={len(raw_text):,}]\n"
        f"Preview: {preview}...\n"
        "Use `read_offloaded_artifact(artifact_id, limit)` only if you need specific rows."
    )
    reduction_pct = (1 - len(compact) / len(raw_text)) * 100
    print(
        f"  [Offload] {request.tool_call['name']}: {len(raw_text):,} chars -> "
        f"{len(compact)} chars ({reduction_pct:.1f}% saved, file={artifact_path.name})"
    )
    return ToolMessage(content=compact, tool_call_id=result.tool_call_id, name=result.name)


@wrap_model_call
def inspect_kv_prefix_and_usage(request: ModelRequest, handler) -> ModelResponse:
    """Measure system+tools prefix hash stability and report token usage per turn."""
    sys_text = getattr(request.system_message, "content", "") if request.system_message else ""
    tool_names = [getattr(t, "name", str(t)) for t in (request.tools or [])]
    prefix_blob = json.dumps({"system": sys_text, "tools": tool_names}, sort_keys=True)
    prefix_hash = hashlib.sha256(prefix_blob.encode("utf-8")).hexdigest()[:12]

    total_msg_chars = sum(len(str(getattr(m, "content", ""))) for m in request.messages)
    print(
        f"  [KV-PrefixAudit] prefix_sha={prefix_hash} | tools={len(tool_names)} | "
        f"msgs={len(request.messages)} | context_chars={total_msg_chars:,}"
    )

    response = handler(request)
    for msg in getattr(response, "result", []) or []:
        usage = getattr(msg, "usage_metadata", None)
        if usage:
            print(
                f"  [TokenUsage] input={usage.get('input_tokens', '?')}, "
                f"output={usage.get('output_tokens', '?')}"
            )
    return response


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


def part_1_offloading_and_kv_prefix(gemini: ChatGoogleGenerativeAI) -> None:
    """Demonstrate artifact offloading, ClearToolUsesEdit, and byte-stable KV prefix."""
    print("--- Part 1: Tool-Output Offloading + ClearToolUsesEdit + Stable KV Prefix ---")
    all_tools = [
        get_table_schema,
        run_telemetry_sql,
        fetch_slow_trace_dump,
        read_offloaded_artifact,
        list_slo_targets,
        export_csv_report,
    ]
    agent = create_agent(
        model=gemini,
        tools=all_tools,
        system_prompt=STATIC_SYSTEM_PROMPT,
        middleware=[
            offload_large_tool_outputs,
            ContextEditingMiddleware(
                edits=[
                    ClearToolUsesEdit(
                        trigger=700,
                        keep=1,
                        placeholder="[older tool output cleared to save context]",
                    )
                ]
            ),
            inspect_kv_prefix_and_usage,
        ],
    )

    # Volatile metadata goes at the TAIL of the HumanMessage, never inside STATIC_SYSTEM_PROMPT!
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "1) Run `SELECT * FROM service_telemetry WHERE service='payments'` first, "
                        "2) also fetch the slow trace dump for 'payments', "
                        "3) then run an aggregate SQL query counting 502 errors per service.\n"
                        f"[request_meta: timestamp={ts}, env=prod]"
                    )
                )
            ]
        }
    )
    print(f"Answer:\n{extract_text(res['messages'][-1].content)}\n")


def part_2_llm_tool_selector(gemini: ChatGoogleGenerativeAI) -> None:
    """Demonstrate LLMToolSelectorMiddleware pruning 6 tools -> max_tools=3."""
    print("--- Part 2: LLMToolSelectorMiddleware (Pruning 6 Tools -> max 3) ---")
    all_tools = [
        get_table_schema,
        run_telemetry_sql,
        fetch_slow_trace_dump,
        read_offloaded_artifact,
        list_slo_targets,
        export_csv_report,
    ]
    agent = create_agent(
        model=gemini,
        tools=all_tools,
        system_prompt=STATIC_SYSTEM_PROMPT,
        middleware=[
            LLMToolSelectorMiddleware(
                model=gemini,
                system_prompt=(
                    "Select the most relevant tools for the user's query. "
                    "Return ONLY the exact snake_case tool names before the colon "
                    "(e.g., 'get_table_schema', 'run_telemetry_sql'), NEVER tool descriptions."
                ),
                max_tools=2,
                always_include=["read_offloaded_artifact"],
                max_retries=2,
            ),
            inspect_kv_prefix_and_usage,
        ],
    )

    res = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Inspect the schema of service_telemetry and count total rows using SQL."
                )
            ]
        }
    )
    print(f"Answer:\n{extract_text(res['messages'][-1].content)}\n")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    # Clean previous demo artifacts so output is deterministic
    if ARTIFACTS_DIR.exists():
        for f in ARTIFACTS_DIR.glob("*.json"):
            f.unlink()

    print("=== Lesson 15-04: Context Compaction, Offloading & KV-Cache Layout ===\n")
    gemini = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    part_1_offloading_and_kv_prefix(gemini)
    part_2_llm_tool_selector(gemini)


if __name__ == "__main__":
    main()
