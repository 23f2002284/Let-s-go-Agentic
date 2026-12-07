from __future__ import annotations

import os
from typing import Annotated, Any, Literal, TypedDict

from deepagents import CompiledSubAgent, SubAgent, create_deep_agent
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


# --- Structured Output Schemas ---

class SpecSummary(BaseModel):
    """Structured output returned by the isolated spec-drafter SubAgent."""

    feature_title: str
    components: list[str]
    trust_boundaries: list[str]
    key_endpoints: list[str]


class ThreatMatrix(BaseModel):
    """Structured STRIDE matrix returned by the CompiledSubAgent graph."""

    top_threats: list[str]
    required_controls: list[str]
    residual_risk: Literal["LOW", "MEDIUM", "HIGH"]


# --- Custom LangGraph CompiledSubAgent (STRIDE Scorer) ---

class ThreatGraphState(TypedDict):
    """State for CompiledSubAgent (MUST include 'messages' to report back to parent)."""

    messages: Annotated[list, add_messages]
    threats: list[str]
    controls: list[str]
    structured_response: ThreatMatrix | None


def analyze_stride_threats(state: ThreatGraphState) -> dict:
    """Node 1: Ask Gemini to extract STRIDE threats from the task prompt."""
    task_text = extract_text(state["messages"][-1].content)
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(ThreatMatrix)
    matrix = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a STRIDE threat-modeling engine. Identify 3 top threats "
                    "and 3 concrete security controls (e.g., HMAC-SHA256, mTLS, SSRF egress allowlist)."
                )
            ),
            HumanMessage(content=task_text),
        ]
    )
    print(f"  [CompiledSubAgent: analyze_stride_threats] Identified {len(matrix.top_threats)} threats")
    return {"threats": matrix.top_threats, "controls": matrix.required_controls}


def compute_deterministic_risk(state: ThreatGraphState) -> dict:
    """Node 2: Deterministic policy check -> sets residual_risk + structured_response."""
    controls_lower = " ".join(state["controls"]).lower()
    has_crypto = any(k in controls_lower for k in ("hmac", "signature", "mtls", "tls"))
    risk: Literal["LOW", "MEDIUM", "HIGH"] = "LOW" if has_crypto else "HIGH"
    final_matrix = ThreatMatrix(
        top_threats=state["threats"],
        required_controls=state["controls"],
        residual_risk=risk,
    )
    print(f"  [CompiledSubAgent: compute_deterministic_risk] residual_risk={risk}")
    return {
        "messages": [AIMessage(content=final_matrix.model_dump_json())],
        "structured_response": final_matrix,
    }


def build_threat_matrix_runnable():
    """Build and compile the custom LangGraph runnable for CompiledSubAgent."""
    graph = StateGraph(ThreatGraphState)
    graph.add_node("analyze_stride", analyze_stride_threats)
    graph.add_node("compute_risk", compute_deterministic_risk)
    graph.add_edge(START, "analyze_stride")
    graph.add_edge("analyze_stride", "compute_risk")
    graph.add_edge("compute_risk", END)
    return graph.compile()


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

    print("=== Lesson 17-04: DeepAgents SubAgents (isolated vs fork) & CompiledSubAgent ===\n")
    gemini = ChatGoogleGenerativeAI(model=CHAT_MODEL)

    spec_drafter: SubAgent = {
        "name": "spec-drafter",
        "description": "Drafts concise architecture specs (components, trust boundaries, endpoints) from scratch.",
        "system_prompt": (
            "You are a Staff Systems Architect. Produce a crisp, practical architecture outline "
            "matching the SpecSummary schema."
        ),
        "tools": [],
        "response_format": SpecSummary,
        "mode": "isolated",
    }

    threat_scorer: CompiledSubAgent = {
        "name": "threat-matrix-graph",
        "description": "Runs deterministic + LLM STRIDE threat modeling and returns a scored ThreatMatrix.",
        "runnable": build_threat_matrix_runnable(),
    }

    devils_advocate: SubAgent = {
        "name": "devils-advocate-critic",
        "description": (
            "Forked reviewer that inherits the parent conversation to catch deployment/constraint "
            "blind spots across the spec and threat model."
        ),
        "system_prompt": (
            "You are a ruthless Staff Security Reviewer. You already see the full parent conversation "
            "and prior tool results. Identify 2 subtle operational or compliance blind spots "
            "(especially regarding deployment/airgap constraints stated by the user) in 3 concise bullets."
        ),
        "tools": [],
        "mode": "fork",
    }

    lead_agent = create_deep_agent(
        model=gemini,
        subagents=[spec_drafter, threat_scorer, devils_advocate],
        system_prompt=(
            "You are a Principal Product Security Lead orchestrating 3 specialists via `task(...)`:\n"
            "1. Delegate architecture drafting to `spec-drafter` (isolated).\n"
            "2. Delegate STRIDE scoring of that spec to `threat-matrix-graph`.\n"
            "3. Delegate final review to `devils-advocate-critic` (fork — simply ask it to critique "
            "the spec and threat model; do NOT re-paste the user's constraints since it inherits context).\n"
            "4. Synthesize one crisp executive Spec & Threat-Model Brief."
        ),
    )

    user_prompt = (
        "Design and threat-model a **Zero-Trust Webhook Relay** for enterprise customers. "
        "Hard constraint: it MUST run inside an **EU-only airgapped VPC** with zero outbound calls "
        "to external SaaS KMS or third-party auth providers."
    )

    delegated_calls: list[str] = []
    final_messages: list[Any] = []

    for update in lead_agent.stream({"messages": [HumanMessage(content=user_prompt)]}, stream_mode="updates"):
        for _node, delta in update.items():
            if not isinstance(delta, dict):
                continue
            for msg in delta.get("messages", []):
                final_messages.append(msg)
                for tc in getattr(msg, "tool_calls", []) or []:
                    if tc["name"] == "task":
                        sub_type = tc["args"].get("subagent_type", "?")
                        delegated_calls.append(sub_type)
                        print(f"[Parent -> task()] Delegating to subagent='{sub_type}'")

    print(f"\nDelegation sequence observed: {delegated_calls}")
    if final_messages:
        print(f"\nFinal Executive Brief:\n{extract_text(final_messages[-1].content)}")


if __name__ == "__main__":
    main()
