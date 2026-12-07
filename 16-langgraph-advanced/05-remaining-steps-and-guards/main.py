from __future__ import annotations

import os
from typing import Any, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.managed import RemainingSteps

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"

COMPETITOR_PROFILES: dict[str, str] = {
    "Stripe": "Developer-first APIs, global acquiring, Radar fraud ML, 2.9%+$0.30 standard pricing.",
    "Adyen": "Unified enterprise commerce + POS, direct card-scheme connections, Interchange++ pricing.",
    "Checkout.com": "High-growth enterprise cross-border acquiring across MENA/EU/APAC, modular risk engine.",
    "Square": "SMB omnichannel POS hardware + software ecosystem, flat-rate merchant onboarding.",
    "Braintree": "PayPal-owned gateway with native Venmo/PayPal wallet checkout and vault portability.",
}


class MarketMapperState(TypedDict):
    """Graph state including LangGraph's managed RemainingSteps countdown."""

    remaining_steps: RemainingSteps
    pending_competitors: list[str]
    researched: list[dict[str, str]]
    status: str
    final_brief: str


def research_next_competitor(state: MarketMapperState) -> dict:
    """Pop the next competitor and gather its positioning snapshot."""
    pending = list(state["pending_competitors"])
    target = pending.pop(0)
    rem = state["remaining_steps"]
    print(f"  [Node: research_next | remaining_steps={rem}] Profiling '{target}'...")

    facts = COMPETITOR_PROFILES.get(target, "No profile available.")
    researched = list(state["researched"])
    researched.append({"competitor": target, "notes": facts})
    return {
        "pending_competitors": pending,
        "researched": researched,
    }


def route_budget_or_continue(
    state: MarketMapperState,
) -> Literal["research_next", "synthesize_brief"]:
    """Guard against GraphRecursionError by reserving >=2 steps for synthesis + END."""
    rem = state["remaining_steps"]
    pending = state["pending_competitors"]

    if not pending:
        print(f"  [Router] All competitors researched (remaining_steps={rem}) -> synthesize_brief")
        return "synthesize_brief"

    if rem <= 2:
        print(
            f"  [Router: BUDGET GUARD] remaining_steps={rem} <= 2 with {len(pending)} pending "
            f"{pending} -> pivoting gracefully to synthesize_brief!"
        )
        return "synthesize_brief"

    return "research_next"


def synthesize_brief(state: MarketMapperState) -> dict:
    """Synthesize a grounded brief disclosing covered vs skipped competitors."""
    researched = state["researched"]
    skipped = state["pending_competitors"]
    status = "wrapped_up_early" if skipped else "complete"

    notes_block = "\n".join(f"- {r['competitor']}: {r['notes']}" for r in researched)
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL)
    resp = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a competitive intelligence analyst. Summarize ONLY the researched "
                    "competitors in 3 crisp bullet points, and explicitly state any skipped competitors "
                    "if step budget ran out."
                )
            ),
            HumanMessage(
                content=(
                    f"Researched ({len(researched)}):\n{notes_block}\n\n"
                    f"Skipped due to step budget ({len(skipped)}): {skipped}"
                )
            ),
        ]
    )
    text = resp.content
    if isinstance(text, list):
        text = "\n".join(
            p.get("text", "") for p in text if isinstance(p, dict) and p.get("type") == "text"
        ).strip()
    return {"status": status, "final_brief": str(text)}


def build_mapper_graph():
    """Compile the budget-aware Competitive Market Mapper graph."""
    graph = StateGraph(MarketMapperState)
    graph.add_node("research_next", research_next_competitor)
    graph.add_node("synthesize_brief", synthesize_brief)

    graph.add_edge(START, "research_next")
    graph.add_conditional_edges(
        "research_next",
        route_budget_or_continue,
        {"research_next": "research_next", "synthesize_brief": "synthesize_brief"},
    )
    graph.add_edge("synthesize_brief", END)
    return graph.compile()


def run_with_budget(app: Any, recursion_limit: int) -> None:
    print(f"\n--- Run with recursion_limit={recursion_limit} (5 competitors queued) ---")
    initial: dict[str, Any] = {
        "pending_competitors": list(COMPETITOR_PROFILES.keys()),
        "researched": [],
        "status": "running",
        "final_brief": "",
    }
    out = app.invoke(initial, config={"recursion_limit": recursion_limit})
    print(
        f"Outcome status={out['status']} | researched={len(out['researched'])}/5 | "
        f"skipped={out['pending_competitors']}"
    )
    print(f"Brief:\n{out['final_brief']}\n")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 16-05: RemainingSteps Graceful Wrap-Up ===")
    app = build_mapper_graph()
    run_with_budget(app, recursion_limit=6)
    run_with_budget(app, recursion_limit=14)


if __name__ == "__main__":
    main()
