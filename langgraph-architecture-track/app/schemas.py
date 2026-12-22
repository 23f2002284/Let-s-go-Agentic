"""Structured Pydantic schemas and shared LLM constants for ClaimFlow Desk."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

MODEL_NAME = "gemini-3.8-flash"


class ParsedClaim(BaseModel):
    """Structured vendor claim extracted from unstructured intake text."""

    vendor: str = Field(description="Legal or trading name of the vendor/payee.")
    amount_usd: float = Field(description="Claimed payout amount expressed as a positive float in USD.")
    currency: str = Field(default="USD", description="3-letter ISO currency code (e.g. USD, EUR, GBP).")
    invoice_id: str = Field(description="Invoice or PO identifier (e.g. INV-9042).")
    category: str = Field(description="Short spend category (e.g. cloud_hosting, travel, consulting).")
    justification: str = Field(description="Concise business reason given for the payout.")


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
