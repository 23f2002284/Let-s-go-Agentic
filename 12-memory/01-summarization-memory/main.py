# WHY THIS FILE EXISTS:
# Phase 6.2.1 — Rolling Summarization Memory.
# Keeps a bounded recent message window (last 2 turns) while automatically
# compressing older turns into a running_summary whenever history exceeds a
# character/token threshold, preserving early facts without blowing context limits.

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
SUMMARIZE_THRESHOLD_CHARS = 450
KEEP_RECENT_MESSAGES = 4  # Keep last 2 human+AI turns verbatim


@dataclass
class SummarizingMemoryChat:
    """Conversation manager that rolls older turns into a concise running summary."""

    llm: ChatGoogleGenerativeAI
    running_summary: str = ""
    recent_messages: list[BaseMessage] = field(default_factory=list)
    summarization_count: int = 0

    def _history_chars(self) -> int:
        return sum(len(str(m.content)) for m in self.recent_messages)

    def _maybe_compress(self) -> None:
        if len(self.recent_messages) <= KEEP_RECENT_MESSAGES:
            return
        if self._history_chars() < SUMMARIZE_THRESHOLD_CHARS:
            return

        to_compress = self.recent_messages[:-KEEP_RECENT_MESSAGES]
        self.recent_messages = self.recent_messages[-KEEP_RECENT_MESSAGES:]

        transcript = "\n".join(
            f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content}"
            for m in to_compress
        )
        prompt = (
            f"Existing summary:\n{self.running_summary or '(none)'}\n\n"
            f"New messages to fold in:\n{transcript}\n\n"
            "Update the concise summary keeping all concrete names, IDs, numbers, and decisions."
        )
        resp = self.llm.invoke(
            [
                SystemMessage(content="Summarize conversation memory concisely without losing facts or IDs."),
                HumanMessage(content=prompt),
            ]
        )
        self.running_summary = str(resp.content).strip()
        self.summarization_count += 1
        print(f"  [Memory Compressed #{self.summarization_count}] summary={self.running_summary[:90]}...")

    def ask(self, user_text: str) -> str:
        self.recent_messages.append(HumanMessage(content=user_text))
        system_parts = ["You are a helpful PulseAPI assistant. Be concise (1-2 sentences)."]
        if self.running_summary:
            system_parts.append(f"Conversation summary so far:\n{self.running_summary}")

        reply = self.llm.invoke([SystemMessage(content="\n\n".join(system_parts)), *self.recent_messages])
        answer = str(reply.content).strip()
        self.recent_messages.append(AIMessage(content=answer))
        self._maybe_compress()
        return answer


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)
    chat = SummarizingMemoryChat(llm=llm)

    turns = [
        "Hi! My name is Aarav and my production workspace ID is ws_horizon_77 on the Pro plan.",
        "Remind me: what HTTP header must we use for PulseAPI authentication vs Bearer tokens?",
        "Also our webhook endpoint had 3 timeouts today — how many retry attempts happen before DLQ?",
        "If we switch to annual billing, how many calendar days do we have for a full refund?",
        "Quick memory check: what is my name, my workspace ID, and my current plan?",
    ]

    print("=== Phase 6.2.1: Rolling Summarization Memory ===")
    last_answer = ""
    for i, msg in enumerate(turns, start=1):
        print(f"\nTurn {i} User: {msg}")
        last_answer = chat.ask(msg)
        print(f"Turn {i} AI:   {last_answer}")

    print(f"\nSummarizations triggered: {chat.summarization_count} | Kept verbatim messages: {len(chat.recent_messages)}")
    assert chat.summarization_count >= 1, "Expected at least one compression cycle."
    assert "Aarav" in last_answer and "ws_horizon_77" in last_answer


if __name__ == "__main__":
    main()
