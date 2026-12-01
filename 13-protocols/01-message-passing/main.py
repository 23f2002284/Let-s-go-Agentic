# WHY THIS FILE EXISTS:
# Phase 6.3.1 — Asynchronous Agent-to-Agent Message Passing via asyncio.Queue.
# Two decoupled agents (PlannerAgent and ReviewerAgent) exchange typed immutable
# AgentMessage envelopes with correlation IDs over dedicated queues, avoiding
# shared mutable globals and cleanly terminating via a sentinel shutdown message.

from __future__ import annotations

import asyncio
import os
import uuid
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"


@dataclass(frozen=True)
class AgentMessage:
    """Typed message envelope passed between independent agents."""

    msg_id: str
    correlation_id: str
    sender: str
    recipient: str
    kind: str  # "REQUEST" | "CRITIQUE" | "APPROVED" | "SHUTDOWN"
    payload: str


async def creator_agent(
    llm: ChatGoogleGenerativeAI,
    inbox: asyncio.Queue[AgentMessage],
    outbox: asyncio.Queue[AgentMessage],
    goal: str,
) -> str:
    """Drafts a checklist, reacts to Reviewer critiques, and returns the final approved text."""
    corr_id = uuid.uuid4().hex[:8]
    draft_resp = await llm.ainvoke(
        [
            SystemMessage(content="Write a crisp 3-bullet PulseAPI launch checklist."),
            HumanMessage(content=goal),
        ]
    )
    current_draft = str(draft_resp.content).strip()
    print(f"[Creator ] Sending draft v1 (corr={corr_id})")
    await outbox.put(
        AgentMessage(
            msg_id=uuid.uuid4().hex[:6],
            correlation_id=corr_id,
            sender="creator",
            recipient="reviewer",
            kind="REQUEST",
            payload=current_draft,
        )
    )

    while True:
        msg = await inbox.get()
        inbox.task_done()
        if msg.correlation_id != corr_id:
            continue
        if msg.kind == "APPROVED":
            print(f"[Creator ] Received APPROVED from {msg.sender}.")
            await outbox.put(
                AgentMessage(
                    msg_id=uuid.uuid4().hex[:6],
                    correlation_id=corr_id,
                    sender="creator",
                    recipient="reviewer",
                    kind="SHUTDOWN",
                    payload="",
                )
            )
            return current_draft
        if msg.kind == "CRITIQUE":
            print(f"[Creator ] Received CRITIQUE: {msg.payload[:80]}...")
            revised = await llm.ainvoke(
                [
                    SystemMessage(content="Revise the 3-bullet checklist to address the reviewer's critique concisely."),
                    HumanMessage(content=f"Current Draft:\n{current_draft}\n\nCritique:\n{msg.payload}"),
                ]
            )
            current_draft = str(revised.content).strip()
            await outbox.put(
                AgentMessage(
                    msg_id=uuid.uuid4().hex[:6],
                    correlation_id=corr_id,
                    sender="creator",
                    recipient="reviewer",
                    kind="REQUEST",
                    payload=current_draft,
                )
            )


async def reviewer_agent(
    llm: ChatGoogleGenerativeAI,
    inbox: asyncio.Queue[AgentMessage],
    outbox: asyncio.Queue[AgentMessage],
    max_rounds: int = 2,
) -> None:
    """Reviews incoming drafts, sends at most one critique round, then approves."""
    rounds = 0
    while True:
        msg = await inbox.get()
        inbox.task_done()
        if msg.kind == "SHUTDOWN":
            print("[Reviewer] Shutdown received.")
            return

        rounds += 1
        if rounds == 1 and max_rounds > 1:
            critique_resp = await llm.ainvoke(
                [
                    SystemMessage(
                        content="You are a strict SRE reviewer. Give ONE specific, actionable improvement (1 sentence) regarding webhook retries or key rotation."
                    ),
                    HumanMessage(content=msg.payload),
                ]
            )
            critique = str(critique_resp.content).strip()
            print(f"[Reviewer] Sending CRITIQUE round {rounds}")
            await outbox.put(
                AgentMessage(
                    msg_id=uuid.uuid4().hex[:6],
                    correlation_id=msg.correlation_id,
                    sender="reviewer",
                    recipient="creator",
                    kind="CRITIQUE",
                    payload=critique,
                )
            )
        else:
            print(f"[Reviewer] Sending APPROVED after {rounds} review(s)")
            await outbox.put(
                AgentMessage(
                    msg_id=uuid.uuid4().hex[:6],
                    correlation_id=msg.correlation_id,
                    sender="reviewer",
                    recipient="creator",
                    kind="APPROVED",
                    payload="Looks production-ready.",
                )
            )


async def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)
    q_to_reviewer: asyncio.Queue[AgentMessage] = asyncio.Queue()
    q_to_creator: asyncio.Queue[AgentMessage] = asyncio.Queue()

    goal = "Create a PulseAPI production integration checklist covering auth headers and webhook verification."
    final_draft, _ = await asyncio.gather(
        creator_agent(llm, q_to_creator, q_to_reviewer, goal),
        reviewer_agent(llm, q_to_reviewer, q_to_creator, max_rounds=2),
    )

    print("\n=== Final Approved Checklist ===")
    print(final_draft)


if __name__ == "__main__":
    asyncio.run(main())
