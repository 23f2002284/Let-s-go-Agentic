# WHY THIS FILE EXISTS:
# Phase 5.4.3 — Structured JSON Logging & Log Aggregation.
# Wraps our CostAndLatencyCallback from 5.4.2 to emit queryable JSON-lines
# (agent_runs.jsonl) keyed by correlation run_id across normal & failing runs,
# then parses the .jsonl file to compute aggregate latency, cost, and errors.

from __future__ import annotations

import importlib.util
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from langchain_core.messages import HumanMessage

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CB_PATH = ROOT_DIR / "08-observability" / "02-custom-callbacks" / "main.py"
_spec = importlib.util.spec_from_file_location("callbacks_module", CB_PATH)
assert _spec and _spec.loader
callbacks_mod = importlib.util.module_from_spec(_spec)
sys.modules["callbacks_module"] = callbacks_mod
_spec.loader.exec_module(callbacks_mod)

traj_agent = callbacks_mod.traj_agent
LOG_FILE = Path(__file__).resolve().parent / "agent_runs.jsonl"


def write_json_event(log_path: Path, event_type: str, run_id: str, **fields) -> None:
    """Append one atomic JSON-line event with UTC timestamp and correlation run_id."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "event": event_type,
        **fields,
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def run_logged_query(app, api_key: str, question: str, log_path: Path) -> str:
    """Execute one agent query and log structured lifecycle & step events."""
    run_id = f"run_{uuid.uuid4().hex[:8]}"
    tracker = callbacks_mod.CostAndLatencyCallback(model_name=traj_agent.CHAT_MODEL)
    write_json_event(log_path, "run_started", run_id, question=question)

    final_answer = ""
    run_status = "ok"
    try:
        result = app.invoke(
            {"messages": [HumanMessage(content=question)], "steps": 0},
            config={"callbacks": [tracker]},
        )
        final_answer = str(result["messages"][-1].content).strip()
    except Exception as exc:
        run_status = f"error: {type(exc).__name__}"
        write_json_event(log_path, "run_error", run_id, error=str(exc))

    for step in tracker.steps:
        write_json_event(
            log_path,
            "step_completed",
            run_id,
            step_index=step.step_index,
            kind=step.kind,
            name=step.name,
            latency_ms=step.latency_ms,
            input_tokens=step.input_tokens,
            output_tokens=step.output_tokens,
            cost_usd=round(step.cost_usd, 8),
            status=step.status,
        )

    total_in, total_out = tracker.total_tokens
    total_ms = round(sum(s.latency_ms for s in tracker.steps), 1)
    write_json_event(
        log_path,
        "run_finished",
        run_id,
        status=run_status,
        steps=len(tracker.steps),
        total_ms=total_ms,
        tokens_in=total_in,
        tokens_out=total_out,
        cost_usd=round(tracker.total_cost_usd, 8),
        answer_preview=final_answer[:80],
    )
    return final_answer


def analyze_logs(log_path: Path) -> dict:
    """Aggregate run metrics directly from the JSON-lines log file."""
    events = [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    finished = [e for e in events if e["event"] == "run_finished"]
    steps = [e for e in events if e["event"] == "step_completed"]
    tool_errors = [
        e for e in steps if e["kind"] == "TOOL" and e["status"] != "ok"
    ]

    total_runs = len(finished)
    avg_ms = round(sum(r["total_ms"] for r in finished) / total_runs, 1) if total_runs else 0.0
    total_cost = sum(r["cost_usd"] for r in finished)

    return {
        "total_events": len(events),
        "total_runs": total_runs,
        "total_steps": len(steps),
        "avg_run_ms": avg_ms,
        "total_cost_usd": round(total_cost, 6),
        "tool_errors": len(tool_errors),
    }


def main() -> None:
    api_key = traj_agent.get_api_key()
    traj_agent.unit_tools._fetch_workspace_record = lambda ws_id: {
        "ws_alpha99": {"plan": "Pro", "monthly_limit": 2_000_000, "status": "active"}
    }.get(ws_id)

    # Start with a fresh log for a deterministic demo run.
    if LOG_FILE.exists():
        LOG_FILE.unlink()

    app = traj_agent.build_agent(api_key)

    queries = [
        "Look up workspace ws_alpha99 and compute overage for 2,150,000 events at $0.002/event.",
        "Look up workspace ws_missing_99 and report its current plan.",
    ]

    for idx, q in enumerate(queries, start=1):
        print(f"\n=== Run {idx} ===")
        print(f"Q: {q}")
        ans = run_logged_query(app, api_key, q, LOG_FILE)
        print(f"A: {ans}")

    summary = analyze_logs(LOG_FILE)
    print("\n=== Structured Log Summary (parsed from agent_runs.jsonl) ===")
    for k, v in summary.items():
        print(f"  {k}: {v}")

    assert summary["total_runs"] == 2
    assert summary["total_events"] >= 6


if __name__ == "__main__":
    main()
