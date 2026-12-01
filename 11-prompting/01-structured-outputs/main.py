# WHY THIS FILE EXISTS:
# Phase 6.1.1 — Strict Nested Structured Outputs with Pydantic & Validation.
# Forces Gemini to always return a typed IncidentTriageReport (nested ActionItems,
# Literal enums, bounded confidence, custom field validator) via include_raw=True
# so parsing errors fail loudly with diagnostic context.

from __future__ import annotations

import os
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, field_validator

CHAT_MODEL = "gemini-2.5-flash"


class ActionItem(BaseModel):
    """Concrete follow-up task assigned to an owner."""

    owner_team: Literal["backend", "security", "billing", "support"]
    task: str = Field(min_length=5)
    priority: Literal["P0", "P1", "P2"]


class IncidentTriageReport(BaseModel):
    """Typed triage report returned unconditionally by the agent."""

    summary: str = Field(description="One-sentence incident summary.")
    severity: Literal["critical", "high", "medium", "low"]
    category: Literal["auth", "webhooks", "billing", "rate_limits"]
    affected_components: list[str] = Field(min_length=1)
    action_items: list[ActionItem] = Field(min_length=1, max_length=4)
    confidence: float = Field(ge=0.0, le=1.0)

    @field_validator("affected_components")
    @classmethod
    def strip_empty_components(cls, items: list[str]) -> list[str]:
        cleaned = [item.strip() for item in items if item.strip()]
        if not cleaned:
            raise ValueError("affected_components must include at least one non-empty item.")
        return cleaned


def triage_incident(raw_report: str, api_key: str) -> IncidentTriageReport:
    """Invoke Gemini with include_raw=True so schema/parse failures fail loudly."""
    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).with_structured_output(IncidentTriageReport, include_raw=True)

    result = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a senior incident triage engineer for PulseAPI. "
                    "Extract a structured IncidentTriageReport from the raw alert."
                )
            ),
            HumanMessage(content=raw_report),
        ]
    )
    if result.get("parsing_error"):
        raise ValueError(f"Structured output parsing failed: {result['parsing_error']}")
    parsed = result.get("parsed")
    if not isinstance(parsed, IncidentTriageReport):
        raise TypeError("Expected parsed IncidentTriageReport object.")
    return parsed


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    alerts = [
        (
            "Alert 1",
            "Customer ws_pro_44 reports all webhook deliveries timing out after 5s on eu-west-1 "
            "and landing in the Dead Letter Queue since 14:10 UTC. HMAC verification also failing on retries.",
        ),
        (
            "Alert 2",
            "User accidentally sent sk_live_ key inside Authorization Bearer header and got HTTP 401; "
            "asks whether rotating keys immediately revokes old keys or gives a grace period.",
        ),
    ]

    for label, text in alerts:
        report = triage_incident(text, api_key)
        print(f"\n=== {label} ===")
        print(report.model_dump_json(indent=2))
        assert isinstance(report, IncidentTriageReport)
        assert len(report.action_items) >= 1


if __name__ == "__main__":
    main()
