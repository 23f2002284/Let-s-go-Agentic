# WHY THIS FILE EXISTS:
# Phase 6.1.3 — Externalized Few-Shot Chains.
# Loads labeled few-shot examples from an external YAML file at runtime, builds a
# FewShotChatMessagePromptTemplate, and classifies ambiguous support tickets into
# exact labels without hardcoding examples inside Python code.

from __future__ import annotations

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
EXAMPLES_PATH = Path(__file__).resolve().parent / "examples" / "ticket_classifier.yaml"


def load_few_shot_spec(path: Path = EXAMPLES_PATH) -> tuple[str, list[dict[str, str]]]:
    """Load task instruction and labeled examples from an external YAML file."""
    if not path.exists():
        raise FileNotFoundError(f"Few-shot YAML file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    task = str(data["task"]).strip()
    examples = [
        {"input": str(ex["input"]).strip(), "output": str(ex["output"]).strip()}
        for ex in data["examples"]
    ]
    if not examples:
        raise ValueError("Few-shot YAML must contain at least one example.")
    return task, examples


def build_few_shot_chain(api_key: str):
    """Build a ChatPromptTemplate | ChatGoogleGenerativeAI classifier from YAML examples."""
    task, examples = load_few_shot_spec()

    example_prompt = ChatPromptTemplate.from_messages(
        [
            ("human", "{input}"),
            ("ai", "{output}"),
        ]
    )
    few_shot_prompt = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=examples,
    )
    final_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", f"{task} Reply with ONLY the single label."),
            few_shot_prompt,
            ("human", "{user_input}"),
        ]
    )
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)
    return final_prompt | llm


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    chain = build_few_shot_chain(api_key)

    test_cases = [
        ("How long after I rotate my secret token does the old one stop working?", "AUTH"),
        ("Our endpoint took 7 seconds to return 200 and now events hit the DLQ.", "WEBHOOKS"),
        ("What do you charge per 1,000 extra events above the Pro allowance?", "BILLING"),
        ("Do you provide managed Postgres hosting?", "OUT_OF_SCOPE"),
    ]

    print("=== Phase 6.1.3: External YAML Few-Shot Classifier ===")
    for text, expected in test_cases:
        predicted = str(chain.invoke({"user_input": text}).content).strip()
        status = "PASS" if predicted == expected else f"FAIL (expected {expected})"
        print(f"  [{status}] '{text[:58]}...' -> {predicted}")
        assert predicted == expected


if __name__ == "__main__":
    main()
