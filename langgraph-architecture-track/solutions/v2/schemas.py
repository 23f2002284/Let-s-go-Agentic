"""Structured schemas and constants (v2)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

MODEL_NAME = "gemini-3.8-flash"


class MemoCritique(BaseModel):
    """Structured compliance critique returned by the critic node."""

    approved: bool = Field(description="True only if memo clearly cites vendor, invoice, amount, and business need.")
    feedback: str = Field(description="Concrete, actionable improvement feedback if not approved; short approval note otherwise.")


def extract_text(response: Any) -> str:
    """Safely normalize a LangChain message response into plain text."""
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
        return "\n".join(parts).strip()
    return str(content).strip()
