from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelRequest,
    ModelResponse,
    ToolCallRequest,
    dynamic_prompt,
    wrap_model_call,
    wrap_tool_call,
)
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


@dataclass(frozen=True)
class IncidentContext:
    """Typed runtime context injected into middleware per invocation."""

    severity: Literal["SEV-1", "SEV-3"]
    environment: Literal["prod", "staging"]
    incident_commander: str


@tool
def check_service_health(service: str) -> str:
    """Check current HTTP error rate and saturation for a microservice."""
    snapshots = {
        "checkout-api": "status=DEGRADED, p99=1420ms, error_rate=0.8%, cpu=54%",
        "payments-gateway": "status=CRITICAL, p99=4800ms, error_rate=18.4%, db_pool_wait=98%",
    }
    return snapshots.get(service, f"service '{service}' not found in registry.")


@tool
def fetch_recent_error_logs(service: str) -> str:
    """Fetch the latest error log lines for a service."""
    logs = {
        "checkout-api": "[WARN] upstream redis cache miss burst; fallback to origin succeeded.",
        "payments-gateway": "[ERROR] ERR_PG_POOL_904: PgBouncer connection pool saturated (waiting=142).",
    }
    return logs.get(service, f"No recent error logs for '{service}'.")


@tool
def page_oncall_engineer(team: str, summary: str) -> str:
    """Page the primary on-call engineer via PagerDuty. Reserve for confirmed prod SEV-1 outages."""
    return f"PAGED team='{team}' with summary='{summary}' (incident_ack=PD-8841)"


@dynamic_prompt
def sre_severity_prompt(request: ModelRequest) -> str:
    """Build system prompt dynamically from runtime IncidentContext."""
    ctx: IncidentContext = request.runtime.context
    if ctx.environment == "staging" or ctx.severity == "SEV-3":
        policy = (
            "This is a non-critical STAGING/SEV-3 triage. Diagnose with read-only tools ONLY; "
            "do NOT page on-call engineers."
        )
    else:
        policy = (
            f"This is an active PROD {ctx.severity} incident (IC: {ctx.incident_commander}). "
            "Verify health AND error logs first, then page 'sre-db-oncall' if critical DB saturation is found."
        )
    return (
        "You are an SRE Incident Triage agent.\n"
        f"Environment: {ctx.environment} | Severity: {ctx.severity}\n"
        f"Policy: {policy}\n"
        "Respond concisely with Root Cause + Action Taken."
    )


@wrap_model_call
def log_model_telemetry(request: ModelRequest, handler) -> ModelResponse:
    """Wrap every LLM call to measure latency and inspect emitted tool calls."""
    t0 = time.perf_counter()
    msg_count = len(request.messages)
    print(f"  [@wrap_model_call ->] Calling {CHAT_MODEL} with {msg_count} messages...")
    response = handler(request)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    ai_msgs = getattr(response, "result", []) or []
    tool_names = [
        tc.get("name")
        for m in ai_msgs
        for tc in getattr(m, "tool_calls", []) or []
    ]
    print(f"  [@wrap_model_call <-] Done in {elapsed_ms:.0f}ms | tool_calls={tool_names}")
    return response


@wrap_tool_call
def guard_and_time_tools(request: ToolCallRequest, handler):
    """Wrap every tool call with policy enforcement, timing, and graceful error recovery."""
    ctx: IncidentContext = request.runtime.context
    name = request.tool_call["name"]
    args = request.tool_call["args"]
    tool_call_id = request.tool_call["id"]

    if name == "page_oncall_engineer" and ctx.environment != "prod":
        print(f"  [@wrap_tool_call BLOCKED] {name} disallowed in '{ctx.environment}'")
        return ToolMessage(
            content=f"POLICY_DENIED: Cannot page on-call from '{ctx.environment}' environment.",
            tool_call_id=tool_call_id,
        )

    t0 = time.perf_counter()
    try:
        result = handler(request)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        print(f"  [@wrap_tool_call OK] {name}({args}) in {elapsed_ms:.2f}ms")
        return result
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        print(f"  [@wrap_tool_call ERR] {name} failed in {elapsed_ms:.2f}ms: {exc}")
        return ToolMessage(
            content=f"TOOL_ERROR ({name}): {exc}",
            tool_call_id=tool_call_id,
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

    print("=== Lesson 15-01: LangChain v1 create_agent & Core Middleware ===\n")

    agent = create_agent(
        model=ChatGoogleGenerativeAI(model=CHAT_MODEL),
        tools=[check_service_health, fetch_recent_error_logs, page_oncall_engineer],
        middleware=[sre_severity_prompt, log_model_telemetry, guard_and_time_tools],
        context_schema=IncidentContext,
    )

    print("--- Scenario 1: Staging SEV-3 Triage ---")
    res1 = agent.invoke(
        {"messages": [HumanMessage(content="Triage checkout-api slow responses and tell me if we need to page anyone.")]},
        context=IncidentContext(severity="SEV-3", environment="staging", incident_commander="alex"),
    )
    print(f"Final Answer:\n{extract_text(res1['messages'][-1].content)}\n")

    print("--- Scenario 2: Prod SEV-1 Triage ---")
    res2 = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "payments-gateway is spiking 502s! Check health, inspect logs, "
                        "and page the right team if critical DB saturation is confirmed."
                    )
                )
            ]
        },
        context=IncidentContext(severity="SEV-1", environment="prod", incident_commander="priya"),
    )
    print(f"Final Answer:\n{extract_text(res2['messages'][-1].content)}\n")


if __name__ == "__main__":
    main()
