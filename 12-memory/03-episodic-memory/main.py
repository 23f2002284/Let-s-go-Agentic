# WHY THIS FILE EXISTS:
# Phase 6.2.3 — Episodic Memory (Learning From Past Agent Runs).
# Saves a structured EpisodeRecord (task, outcome, lesson_learned, pitfall_to_avoid)
# after each run into episodes.jsonl, then injects past relevant episodes before
# starting a new task so the agent avoids repeating historical mistakes.

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

CHAT_MODEL = "gemini-2.5-flash"
EPISODES_FILE = Path(__file__).resolve().parent / "episodes.jsonl"


class EpisodeRecord(BaseModel):
    """Structured reflection saved after an agent run completes."""

    task_domain: str = Field(description="Short topic tag, e.g. 'pulseapi-auth' or 'webhooks'.")
    outcome: Literal["success", "failure"]
    lesson_learned: str
    pitfall_to_avoid: str


def save_episode(episode: EpisodeRecord, path: Path = EPISODES_FILE) -> None:
    payload = {
        "ts": datetime.now(timezone.utc).isoformat(),
        **episode.model_dump(),
    }
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload) + "\n")


def recall_episodes(query: str, path: Path = EPISODES_FILE, limit: int = 3) -> list[dict]:
    """Retrieve matching past episodes using keyword overlap + recency."""
    if not path.exists():
        return []
    words = {w.strip(".,?!").lower() for w in query.split() if len(w) > 3}
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    scored: list[tuple[int, dict]] = []
    for row in rows:
        haystack = f"{row['task_domain']} {row['lesson_learned']} {row['pitfall_to_avoid']}".lower()
        overlap = sum(1 for w in words if w in haystack)
        if overlap > 0:
            scored.append((overlap, row))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [row for _, row in scored[:limit]]


def reflect_on_run(reflector_llm, task: str, trace_outcome: str) -> EpisodeRecord:
    """Ask LLM to distill an actionable EpisodeRecord from a finished run."""
    return reflector_llm.invoke(
        [
            SystemMessage(
                content=(
                    "Distill this agent run into a reusable EpisodeRecord so future runs "
                    "repeat wins and avoid the exact pitfall."
                )
            ),
            HumanMessage(content=f"Task: {task}\nRun Outcome:\n{trace_outcome}"),
        ]
    )


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    if EPISODES_FILE.exists():
        EPISODES_FILE.unlink()

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, google_api_key=api_key, temperature=0)
    reflector = llm.with_structured_output(EpisodeRecord)

    print("=== Run 1: Recording a Failed Attempt as Episodic Memory ===")
    ep1 = reflect_on_run(
        reflector,
        task="Call PulseAPI /events endpoint with secret key",
        trace_outcome="FAILED with HTTP 401 because client sent 'Authorization: Bearer sk_live_123' instead of 'X-Pulse-Key'.",
    )
    save_episode(ep1)
    print("Saved Episode 1:", ep1.model_dump())

    print("\n=== Run 2: New Task Recalls Past Episode Before Acting ===")
    new_task = "Generate a Python curl/httpx snippet to authenticate a PulseAPI /events request."
    past = recall_episodes(new_task)
    episodes_ctx = "\n".join(
        f"- Past {e['outcome']} ({e['task_domain']}): {e['lesson_learned']} | Avoid: {e['pitfall_to_avoid']}"
        for e in past
    )
    print("Recalled episodes:", len(past))

    reply = llm.invoke(
        [
            SystemMessage(
                content=(
                    "Use past episodic lessons below so you never repeat historical mistakes.\n\n"
                    f"Past Episodes:\n{episodes_ctx}"
                )
            ),
            HumanMessage(content=new_task),
        ]
    )
    answer = str(reply.content).strip()
    print(f"A:\n{answer}")
    assert "X-Pulse-Key" in answer


if __name__ == "__main__":
    main()
