"""Node functions for ClaimFlow Desk (v0)."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from .schemas import MODEL_NAME, ParsedClaim
from .state import ClaimState


def parse_claim(state: ClaimState) -> dict:
    """Extract structured claim fields via live gemini-3.8-flash."""
    llm = ChatGoogleGenerativeAI(model=MODEL_NAME).with_structured_output(ParsedClaim)
    parsed: ParsedClaim = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a financial claims intake analyst. Extract accurate invoice details "
                    "from the incoming request. Convert the currency code to uppercase ISO format "
                    "and return numeric amount_usd without currency symbols."
                )
            ),
            HumanMessage(content=state["raw_text"]),
        ]
    )
    return {
        "invoice_id": parsed.invoice_id,
        "vendor": parsed.vendor,
        "amount_usd": float(parsed.amount_usd),
        "currency": parsed.currency.upper(),
        "category": parsed.category,
        "justification": parsed.justification,
    }


def draft_decision(state: ClaimState) -> dict:
    """Create initial pending-review decision and clean summary."""
    summary = (
        f"Claim {state['invoice_id']} for {state['vendor']} "
        f"(${state['amount_usd']:,.2f} {state['currency']}) queued for review "
        f"[{state['category']}]."
    )
    draft_notes = f"Internal intake note: justification='{state['justification']}'"
    return {
        "status": "pending_review",
        "draft_notes": draft_notes,
        "summary": summary,
    }
