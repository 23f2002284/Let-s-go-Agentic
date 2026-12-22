"""
Module 24-06 (Stanford CS329Z Lectures 07, 18 ACI & 19 — Memory & Proactive Agents):
Generative Agents Memory Stream, MemGPT OS Paging & Proactive General User Models (GUM).

Demonstrates:
  Part A: Generative Agents Memory Stream — scores memories by Recency x Importance x Relevance
          and triggers hierarchical Reflection nodes when cumulative importance crosses a budget.
  Part B: MemGPT OS-Tiered Paging — keeps working RAM context under a hard token limit while
          explicitly paging overflow to archival storage and paging facts back in on demand.
  Part C: GUM (General User Model) + Mixed-Initiative Proactivity — infers calibrated user goals
          from passive observation events, guards third-party/bystander data, and chooses between
          SILENT_NOOP, BACKGROUND_PREP, and PROACTIVE_SUGGEST via Horvitz Expected Utility.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from utils.response_utils import fetch_response_text  # noqa: E402

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


# ---------------------------------------------------------------------------
# Part A: Generative Agents Memory Stream & Reflection Synthesis (Park et al.)
# ---------------------------------------------------------------------------


@dataclass
class MemoryEntry:
    mem_id: str
    step: int
    last_accessed_step: int
    text: str
    importance: float  # 1.0 .. 10.0
    kind: str = "observation"  # "observation" | "reflection"


def _token_overlap_sim(a: str, b: str) -> float:
    ta = set(re.findall(r"[a-z0-9_]+", a.lower()))
    tb = set(re.findall(r"[a-z0-9_]+", b.lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / (len(ta | tb) ** 0.5 * len(ta) ** 0.5 + 1e-9)


def score_memory_entry(
    entry: MemoryEntry,
    current_step: int,
    query: str,
    decay: float = 0.94,
    w_recency: float = 0.30,
    w_importance: float = 0.30,
    w_relevance: float = 0.40,
) -> float:
    """
    Generative Agents retrieval equation: weighted sum of
      - exponential recency decay since last access
      - normalized importance (1..10 -> 0.1..1.0)
      - query relevance
    """
    age = max(0, current_step - entry.last_accessed_step)
    recency = decay ** age
    imp_norm = max(0.0, min(1.0, entry.importance / 10.0))
    relevance = max(0.0, min(1.0, _token_overlap_sim(query, entry.text)))
    return w_recency * recency + w_importance * imp_norm + w_relevance * relevance


class MemoryStream:
    def __init__(self, reflection_threshold: float = 22.0) -> None:
        self.entries: list[MemoryEntry] = []
        self.reflection_threshold = reflection_threshold
        self._unreflected_importance = 0.0

    def add_observation(self, mem_id: str, step: int, text: str, importance: float) -> MemoryEntry:
        entry = MemoryEntry(
            mem_id=mem_id,
            step=step,
            last_accessed_step=step,
            text=text,
            importance=importance,
            kind="observation",
        )
        self.entries.append(entry)
        self._unreflected_importance += importance
        return entry

    def retrieve(self, current_step: int, query: str, top_k: int = 3) -> list[tuple[MemoryEntry, float]]:
        scored = [(e, score_memory_entry(e, current_step, query)) for e in self.entries]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        chosen = scored[:top_k]
        for e, _ in chosen:
            e.last_accessed_step = current_step
        return chosen

    def maybe_reflect(
        self,
        current_step: int,
        synthesizer_fn: Callable[[list[MemoryEntry]], str],
    ) -> MemoryEntry | None:
        """Promote high-level insights whenever cumulative recent importance exceeds threshold."""
        if self._unreflected_importance < self.reflection_threshold:
            return None
        recent_obs = [e for e in self.entries if e.kind == "observation"][-4:]
        insight = synthesizer_fn(recent_obs).strip()
        ref = MemoryEntry(
            mem_id=f"refl-{current_step}",
            step=current_step,
            last_accessed_step=current_step,
            text=insight,
            importance=9.0,
            kind="reflection",
        )
        self.entries.append(ref)
        self._unreflected_importance = 0.0
        return ref


# ---------------------------------------------------------------------------
# Part B: MemGPT OS-Tiered Paging (Main Working Context <-> Archival Store)
# ---------------------------------------------------------------------------


class MemGPTContextPager:
    """
    Bounded working-memory tier backed by searchable external archival storage.
    Automatically pages oldest working items to archive when capacity fills, and
    pages relevant archival snippets back into working memory on lookup.
    """

    def __init__(self, max_working_items: int = 3) -> None:
        self.max_working_items = max_working_items
        self.working: list[str] = []
        self.archival: list[str] = []

    def push_working(self, note: str) -> None:
        self.working.append(note)
        while len(self.working) > self.max_working_items:
            evicted = self.working.pop(0)
            self.archival.append(evicted)

    def archival_search_and_page_in(self, query: str) -> str | None:
        """Search archival tier and promote the best matching item back into working RAM."""
        if not self.archival:
            return None
        best = max(self.archival, key=lambda item: _token_overlap_sim(query, item))
        if _token_overlap_sim(query, best) <= 0.0:
            return None
        self.archival.remove(best)
        self.push_working(f"[Paged-In] {best}")
        return best


# ---------------------------------------------------------------------------
# Part C: General User Model (GUM) & Horvitz Mixed-Initiative Decision Gate
# ---------------------------------------------------------------------------


class UserHypothesis(BaseModel):
    hypothesis: str
    confidence: float = Field(ge=0.0, le=1.0, description="Calibrated probability the user actually needs this help.")
    proposed_action: str
    contains_bystander_data: bool = Field(
        default=False,
        description="True if proactive output exposes another person's private messages/screen state.",
    )


def decide_proactive_intervention(
    hyp: UserHypothesis,
    benefit_if_helpful: float = 10.0,
    cost_if_false_alarm: float = 12.0,
    background_threshold: float = 0.35,
) -> dict[str, Any]:
    """
    Horvitz Mixed-Initiative Expected Utility formula (CS329Z L19):
      net_utility = p * U_act - (1 - p) * C_interrupt
    Returns:
      - SILENT_NOOP if bystander privacy risk is detected OR utility & confidence are too low
      - BACKGROUND_PREP if confidence >= background_threshold but interrupting user has net utility <= 0
      - PROACTIVE_SUGGEST if net_utility > 0 and bystander-safe
    """
    if hyp.contains_bystander_data:
        return {
            "decision": "SILENT_NOOP",
            "net_utility": -99.0,
            "reason": "Blocked proactive surface: touches third-party bystander data.",
        }

    p = hyp.confidence
    net_utility = p * benefit_if_helpful - (1.0 - p) * cost_if_false_alarm

    if net_utility > 0.0:
        return {
            "decision": "PROACTIVE_SUGGEST",
            "net_utility": round(net_utility, 3),
            "reason": f"High expected utility ({net_utility:.2f} > 0); worth interrupting user.",
        }
    if p >= background_threshold:
        return {
            "decision": "BACKGROUND_PREP",
            "net_utility": round(net_utility, 3),
            "reason": (
                f"Moderate confidence ({p:.2f}), net interruption utility <= 0 ({net_utility:.2f}); "
                "stage preparation silently without interrupting."
            ),
        }
    return {
        "decision": "SILENT_NOOP",
        "net_utility": round(net_utility, 3),
        "reason": f"Low confidence ({p:.2f}) and negative net utility ({net_utility:.2f}); stay silent.",
    }


def _make_gemini_reflector() -> Callable[[list[MemoryEntry]], str]:
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL, temperature=0.0)

    def synth(obs: list[MemoryEntry]) -> str:
        joined = "\n".join(f"- [step {o.step}, imp={o.importance}] {o.text}" for o in obs)
        resp = llm.invoke(
            [
                SystemMessage(content="Synthesize 1 concise General User Model insight from these recent observations."),
                HumanMessage(content=joined),
            ]
        )
        return fetch_response_text(resp)

    return synth


def run_demo() -> None:
    print("=== Module 24-06: Generative Memory Stream, MemGPT & Proactive GUM ===\n")

    has_key = bool(os.getenv("GEMINI_API_KEY"))
    stream = MemoryStream(reflection_threshold=20.0)
    stream.add_observation("obs-1", 1, "Opened Postgres migration diff and checked staging backup snapshot.", 7.0)
    stream.add_observation("obs-2", 2, "Edited checkout/README.md deployment notes.", 3.0)
    stream.add_observation("obs-3", 4, "Repeatedly re-ran pytest migration integration tests after schema tweak.", 8.0)
    stream.add_observation("obs-4", 5, "Got advisor Slack DM asking if CS329Z demo slides are finalized.", 6.0)

    synth_fn = (
        _make_gemini_reflector()
        if has_key
        else (lambda obs: "User runs staging backups & pytest migration gates before risky schema deploys and has an upcoming demo.")
    )
    refl = stream.maybe_reflect(current_step=6, synthesizer_fn=synth_fn)
    print(f"Part A (Generative Agents Memory Stream + Reflection — {'Live Gemini' if has_key else 'Offline Fallback'}):")
    if refl:
        print(f"  Promoted Reflection [{refl.mem_id}]: {refl.text}")
    top2 = stream.retrieve(current_step=8, query="database migration pytest staging backup", top_k=2)
    print("  Top-2 Retrieved Memories:", [(e.mem_id, e.kind, round(s, 3)) for e, s in top2])

    print("\nPart B (MemGPT OS-Tiered Paging, max_working_items=2):")
    pager = MemGPTContextPager(max_working_items=2)
    pager.push_working("Deploy pin: prod cluster target is us-west-2.")
    pager.push_working("Reviewed CSS font sizes on landing page.")
    pager.push_working("Checking Slack unread messages.")
    print(f"  Working RAM before search: {pager.working}")
    print(f"  Archival store:            {pager.archival}")
    paged = pager.archival_search_and_page_in("prod cluster target deploy")
    print(f"  Paged back from archive:   {paged!r}")
    print(f"  Working RAM after page-in: {pager.working}")

    print("\nPart C (GUM Hypotheses + Horvitz Mixed-Initiative Gate):")
    hyps = [
        UserHypothesis(
            hypothesis="User is preparing risky DB migration without a dry-run lock check.",
            confidence=0.82,
            proposed_action="Proactively offer a 1-click staging dry-run check.",
        ),
        UserHypothesis(
            hypothesis="User might want flight status for tomorrow's trip.",
            confidence=0.42,
            proposed_action="Prefetch flight gate quietly in background.",
        ),
        UserHypothesis(
            hypothesis="Summarize bystander's private medical Slack preview visible on screen.",
            confidence=0.91,
            proposed_action="Draft Slack summary mentioning third party's screen message.",
            contains_bystander_data=True,
        ),
    ]
    for h in hyps:
        d = decide_proactive_intervention(h)
        print(f"  p={h.confidence:.2f} | bystander={str(h.contains_bystander_data):5s} -> {d['decision']:17s} (U={d['net_utility']}) | {d['reason']}")


if __name__ == "__main__":
    run_demo()
