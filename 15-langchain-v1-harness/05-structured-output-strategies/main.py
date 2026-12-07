from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.agents.structured_output import ProviderStrategy, ToolStrategy
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, model_validator

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


class SimpleInvoice(BaseModel):
    """Lightweight schema for routine low-risk invoices."""

    vendor: str = Field(description="Vendor or supplier name.")
    invoice_id: str = Field(description="Invoice number.")
    total_usd: float = Field(description="Total invoice amount in USD.")
    due_date: str = Field(description="Due date or payment term.")


class LineItem(BaseModel):
    description: str
    amount_usd: float


class ValidatedInvoice(BaseModel):
    """Invoice schema enforcing cross-field line-item math via Pydantic validator."""

    vendor: str
    invoice_id: str
    line_items: list[LineItem]
    total_usd: float

    @model_validator(mode="after")
    def verify_line_items_sum(self) -> "ValidatedInvoice":
        computed = round(sum(item.amount_usd for item in self.line_items), 2)
        if abs(computed - round(self.total_usd, 2)) > 0.01:
            raise ValueError(
                f"Line items sum ({computed}) does not match total_usd ({self.total_usd}). Fix your extraction."
            )
        return self


class DetailedContractAudit(BaseModel):
    """Escalated schema used when contracts mention MSAs, indemnity, or large amounts."""

    vendor: str
    contract_id: str
    total_commitment_usd: float
    auto_renews: bool = Field(description="Whether the agreement has an auto-renewal clause.")
    indemnity_cap: str = Field(description="Liability or indemnity cap summary.")
    risk_flags: list[str] = Field(description="Legal or financial review flags.")
    recommended_approver: Literal["finance_manager", "vp_legal", "cfo"]


@dataclass(frozen=True)
class ExtractionContext:
    force_audit: bool = False


@wrap_model_call
def escalate_schema_if_contract(request: ModelRequest, handler) -> ModelResponse:
    """Dynamically upgrade response_format from SimpleInvoice -> DetailedContractAudit."""
    ctx: ExtractionContext = request.runtime.context
    full_text = " ".join(str(getattr(m, "content", "")) for m in request.messages).lower()
    needs_audit = ctx.force_audit or any(
        kw in full_text for kw in ("msa", "indemnity", "auto-renew", "liability cap")
    )

    if needs_audit:
        print("  [@wrap_model_call] Narrowing response_format -> ToolStrategy(DetailedContractAudit)")
        request = request.override(response_format=ToolStrategy(DetailedContractAudit))
    else:
        print("  [@wrap_model_call] Narrowing response_format -> ToolStrategy(SimpleInvoice)")
        request = request.override(response_format=ToolStrategy(SimpleInvoice))
    return handler(request)


def part_1_provider_strategy(gemini: ChatGoogleGenerativeAI) -> None:
    """Part 1: Native provider-enforced JSON schema via ProviderStrategy."""
    print("--- Part 1: ProviderStrategy(SimpleInvoice) ---")
    agent = create_agent(
        model=gemini,
        tools=[],
        system_prompt="Extract invoice fields accurately.",
        response_format=ProviderStrategy(SimpleInvoice),
    )
    res = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Invoice INV-882 from Linear Labs for $450.00 USD, Net 30 (due 2027-01-15)."
                )
            ]
        }
    )
    parsed: SimpleInvoice = res["structured_response"]
    print(f"Type: {type(parsed).__name__} -> {parsed.model_dump()}\n")


def part_2_tool_strategy_with_validation(gemini: ChatGoogleGenerativeAI) -> None:
    """Part 2: ToolStrategy with handle_errors=True + Pydantic cross-field math validator."""
    print("--- Part 2: ToolStrategy(ValidatedInvoice, handle_errors=True) ---")
    agent = create_agent(
        model=gemini,
        tools=[],
        system_prompt="Extract all line items and total_usd accurately so line_items sum to total_usd.",
        response_format=ToolStrategy(ValidatedInvoice, handle_errors=True),
    )
    res = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "Invoice INV-904 from CloudScale Infra: "
                        "GPU Compute $1,200.00 + Egress Bandwidth $185.50 + Support $114.50 = Total $1,500.00."
                    )
                )
            ]
        }
    )
    parsed: ValidatedInvoice = res["structured_response"]
    print(
        f"Type: {type(parsed).__name__} | items={len(parsed.line_items)} | "
        f"sum={sum(i.amount_usd for i in parsed.line_items):.2f} == total={parsed.total_usd:.2f}\n"
    )


def part_3_dynamic_schema_upgrade(gemini: ChatGoogleGenerativeAI) -> None:
    """Part 3: Single compiled agent dynamically escalating SimpleInvoice -> DetailedContractAudit."""
    print("--- Part 3: Dynamic Schema Upgrade via @wrap_model_call ---")
    agent = create_agent(
        model=gemini,
        tools=[],
        system_prompt="Extract structured financial/contract data matching the requested output schema.",
        # Declare the full Union upfront so ToolNode registers both output tools;
        # middleware narrows to the exact schema per request.
        response_format=ToolStrategy(SimpleInvoice | DetailedContractAudit),
        middleware=[escalate_schema_if_contract],
        context_schema=ExtractionContext,
    )

    print("Case A (routine SaaS bill):")
    res_a = agent.invoke(
        {"messages": [HumanMessage(content="Invoice INV-101 from Figma for $180.00 due 2027-01-05.")]},
        context=ExtractionContext(force_audit=False),
    )
    out_a = res_a["structured_response"]
    print(f"  Result type={type(out_a).__name__} -> {out_a.model_dump()}\n")

    print("Case B (high-risk MSA contract):")
    res_b = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "Contract MSA-2026-99 with Nexus Data Corp for $42,000/year. "
                        "Includes 12-month auto-renew unless cancelled 60 days prior and "
                        "an unlimited indemnity clause with 1x annual fee liability cap."
                    )
                )
            ]
        },
        context=ExtractionContext(force_audit=False),
    )
    out_b = res_b["structured_response"]
    print(f"  Result type={type(out_b).__name__} -> {out_b.model_dump()}\n")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 15-05: ProviderStrategy vs ToolStrategy & Dynamic Upgrade ===\n")
    gemini = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    part_1_provider_strategy(gemini)
    part_2_tool_strategy_with_validation(gemini)
    part_3_dynamic_schema_upgrade(gemini)


if __name__ == "__main__":
    main()
