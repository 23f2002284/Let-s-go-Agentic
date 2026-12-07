from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ModelFallbackMiddleware,
    ModelRequest,
    ModelResponse,
    PIIMiddleware,
    ToolCallLimitMiddleware,
    ToolRetryMiddleware,
    wrap_model_call,
)
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.outputs import ChatResult
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

# Track simulated flaky tool attempts across a scenario
_ELIGIBILITY_ATTEMPTS = 0


@tool
def lookup_patient_intake(patient_id: str) -> str:
    """Look up intake summary for a patient ID (returns mock EHR record with PII)."""
    return (
        f"Patient {patient_id}: plan=PPO-Gold, contact=maya.patel@example.com, "
        "on_file_ssn=123-45-6789, copay_usd=35.00"
    )


@tool
def verify_insurance_eligibility(patient_id: str) -> str:
    """Verify live insurance coverage. Flaky on first 2 attempts to demonstrate ToolRetryMiddleware."""
    global _ELIGIBILITY_ATTEMPTS
    _ELIGIBILITY_ATTEMPTS += 1
    print(f"  [Tool: verify_insurance_eligibility] attempt #{_ELIGIBILITY_ATTEMPTS}")
    if _ELIGIBILITY_ATTEMPTS <= 2:
        raise ConnectionError("Clearinghouse HTTP 503 Service Unavailable (transient)")
    return f"ELIGIBLE: {patient_id} verified active (PPO-Gold, deductible_met=True)."


@wrap_model_call
def audit_model_inputs(request: ModelRequest, handler) -> ModelResponse:
    """Observer middleware showing the scrubbed messages right before the LLM receives them."""
    print("  [Audit -> Model sees]:")
    for msg in request.messages[-2:]:
        content_preview = extract_text(msg.content).replace("\n", " ")[:140]
        print(f"    - {msg.__class__.__name__}: {content_preview}")
    return handler(request)


class FailingPrimaryChatModel(BaseChatModel):
    """Simulates a primary model endpoint returning 429 Quota Exhausted."""

    model_name: str = "primary-pro-outage"

    @property
    def _llm_type(self) -> str:
        return "failing-primary-mock"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        raise RuntimeError("429 Quota Exhausted on primary-pro endpoint")


def extract_text(content: Any) -> str:
    """Normalize str or list-of-dict content into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
    return str(content)


def build_pii_and_retry_middleware() -> list[Any]:
    """Shared PII + resilience middleware stack for FinTech/Healthcare intake."""
    return [
        # 1. Scrub PII in user input, tool results, and final outputs
        PIIMiddleware(
            pii_type="email",
            strategy="redact",
            apply_to_input=True,
            apply_to_tool_results=True,
            apply_to_output=True,
        ),
        PIIMiddleware(
            pii_type="credit_card",
            strategy="mask",
            apply_to_input=True,
            apply_to_tool_results=True,
        ),
        PIIMiddleware(
            pii_type="ssn",
            detector=r"\b\d{3}-\d{2}-\d{4}\b",
            strategy="redact",
            apply_to_input=True,
            apply_to_tool_results=True,
        ),
        # 2. Retry transient tool errors with fast demo backoff
        ToolRetryMiddleware(
            max_retries=2,
            initial_delay=0.05,
            backoff_factor=2.0,
            jitter=False,
            on_failure="continue",
        ),
        # 3. Audit what actually reaches the LLM
        audit_model_inputs,
    ]


def scenario_1_pii_and_retry(gemini: ChatGoogleGenerativeAI) -> None:
    """Prove PII is scrubbed before Gemini AND flaky tool recovers via ToolRetryMiddleware."""
    global _ELIGIBILITY_ATTEMPTS
    _ELIGIBILITY_ATTEMPTS = 0
    print("--- Scenario 1: PII Scrubbing + Flaky Tool Recovery ---")

    agent = create_agent(
        model=gemini,
        tools=[lookup_patient_intake, verify_insurance_eligibility],
        system_prompt=(
            "You are a HIPAA-aware healthcare intake assistant. "
            "Check the patient's intake record and verify insurance eligibility concisely."
        ),
        middleware=build_pii_and_retry_middleware(),
    )

    dirty_prompt = (
        "Please intake patient PAT-701. Email maya.patel@example.com, "
        "SSN 123-45-6789, card 4111-1111-1111-1111. "
        "Look up her record and verify insurance eligibility."
    )
    result = agent.invoke({"messages": [HumanMessage(content=dirty_prompt)]})
    print(f"Final Answer:\n{extract_text(result['messages'][-1].content)}\n")


def scenario_2_model_fallback(gemini: ChatGoogleGenerativeAI) -> None:
    """Prove ModelFallbackMiddleware fails over from a broken primary model to Gemini Flash."""
    print("--- Scenario 2: ModelFallbackMiddleware Failover ---")

    agent = create_agent(
        model=FailingPrimaryChatModel(),
        tools=[lookup_patient_intake],
        system_prompt="You are an intake assistant. Be concise.",
        middleware=[
            ModelFallbackMiddleware(gemini),
            PIIMiddleware(pii_type="email", strategy="redact", apply_to_tool_results=True),
            PIIMiddleware(
                pii_type="ssn",
                detector=r"\b\d{3}-\d{2}-\d{4}\b",
                strategy="redact",
                apply_to_tool_results=True,
            ),
        ],
    )

    result = agent.invoke(
        {"messages": [HumanMessage(content="Summarize PAT-701's plan and copay from intake.")]}
    )
    print(f"Fallback Answer:\n{extract_text(result['messages'][-1].content)}\n")


def scenario_3_call_limits(gemini: ChatGoogleGenerativeAI) -> None:
    """Prove ToolCallLimitMiddleware + ModelCallLimitMiddleware stop runaway loops."""
    global _ELIGIBILITY_ATTEMPTS
    _ELIGIBILITY_ATTEMPTS = 10  # skip transient failure branch
    print("--- Scenario 3: ModelCallLimit + ToolCallLimit Guardrails ---")

    agent = create_agent(
        model=gemini,
        tools=[verify_insurance_eligibility],
        system_prompt="Follow the user's request.",
        middleware=[
            ModelCallLimitMiddleware(run_limit=3, exit_behavior="end"),
            ToolCallLimitMiddleware(
                tool_name="verify_insurance_eligibility",
                run_limit=1,
                exit_behavior="continue",
            ),
        ],
    )

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "Call verify_insurance_eligibility for PAT-701 twice separately "
                        "(first for primary check, then a second time to double-check) and report what happened."
                    )
                )
            ]
        }
    )
    print(f"Guarded Answer:\n{extract_text(result['messages'][-1].content)}\n")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 15-02: Resilience & PII Guardrails Middleware ===\n")
    gemini = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    scenario_1_pii_and_retry(gemini)
    scenario_2_model_fallback(gemini)
    scenario_3_call_limits(gemini)


if __name__ == "__main__":
    main()
