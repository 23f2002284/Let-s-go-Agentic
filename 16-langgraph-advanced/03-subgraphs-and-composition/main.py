from __future__ import annotations

import os
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


# --- Parent Graph Schema ---

class DueDiligenceState(TypedDict):
    """Top-level pipeline state (notice NO private legal scratch notes live here!)."""

    company: str
    revenue_arr_m: float
    financial_summary: str
    legal_risk_score: int
    legal_red_flags: list[str]
    compliance_decision: str
    final_memo: str


# --- Pattern 1: Shared-Schema Subgraph (Financials) ---

def pull_arr_metrics(state: DueDiligenceState) -> dict:
    """Shared-schema subgraph node 1: fetch ARR & growth."""
    print(f"  [Subgraph: financials | pull_arr_metrics] Loading metrics for {state['company']}...")
    return {"revenue_arr_m": 18.4}


def analyze_unit_economics(state: DueDiligenceState) -> dict:
    """Shared-schema subgraph node 2: summarize financial health."""
    summary = (
        f"{state['company']} ARR=${state['revenue_arr_m']}M, NRR=118%, gross_margin=76%."
    )
    print(f"  [Subgraph: financials | analyze_unit_economics] {summary}")
    return {"financial_summary": summary}


def build_financials_subgraph():
    """Compiled subgraph sharing DueDiligenceState directly with the parent."""
    sub = StateGraph(DueDiligenceState)
    sub.add_node("pull_arr_metrics", pull_arr_metrics)
    sub.add_node("analyze_unit_economics", analyze_unit_economics)
    sub.add_edge(START, "pull_arr_metrics")
    sub.add_edge("pull_arr_metrics", "analyze_unit_economics")
    sub.add_edge("analyze_unit_economics", END)
    return sub.compile()


# --- Pattern 2: Private-Schema Subgraph via Adapter (Legal Risk) ---

class LegalAssessment(BaseModel):
    risk_score: int = Field(ge=1, le=10, description="1 (clean) to 10 (severe legal risk).")
    red_flags: list[str] = Field(description="Concise list of material legal issues.")
    scratch_rationale: str = Field(description="Detailed internal legal reasoning.")


class LegalPrivateState(TypedDict):
    """Isolated subgraph schema: raw_clauses and internal_scratch_notes stay private."""

    target_name: str
    raw_clauses: list[str]
    internal_scratch_notes: str
    risk_score: int
    red_flags: list[str]


def load_dataroom_clauses(state: LegalPrivateState) -> dict:
    """Private subgraph node 1: load raw diligence disclosures."""
    clauses = [
        "Pending IP infringement claim filed by FinCore Labs (seeking $4.2M).",
        "Change-of-control clause requires written consent from top-2 banking partners.",
        "Open-source AGPL dependency discovered in legacy payment router.",
    ]
    print(f"  [Subgraph: legal (PRIVATE) | load_dataroom_clauses] Loaded {len(clauses)} clauses")
    return {"raw_clauses": clauses}


def score_legal_risk(state: LegalPrivateState) -> dict:
    """Private subgraph node 2: Gemini evaluates raw clauses into structured risk + private notes."""
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(LegalAssessment)
    assessment = llm.invoke(
        [
            SystemMessage(
                content="You are an M&A legal diligence analyst. Score risk 1-10 accurately."
            ),
            HumanMessage(
                content=(
                    f"Target: {state['target_name']}\nClauses:\n- "
                    + "\n- ".join(state["raw_clauses"])
                )
            ),
        ]
    )
    print(
        f"  [Subgraph: legal (PRIVATE) | score_legal_risk] score={assessment.risk_score}/10, "
        f"flags={len(assessment.red_flags)}"
    )
    return {
        "internal_scratch_notes": assessment.scratch_rationale,
        "risk_score": assessment.risk_score,
        "red_flags": assessment.red_flags,
    }


LEGAL_PRIVATE_APP = (
    lambda: (
        g := StateGraph(LegalPrivateState),
        g.add_node("load_dataroom_clauses", load_dataroom_clauses),
        g.add_node("score_legal_risk", score_legal_risk),
        g.add_edge(START, "load_dataroom_clauses"),
        g.add_edge("load_dataroom_clauses", "score_legal_risk"),
        g.add_edge("score_legal_risk", END),
        g.compile(),
    )[-1]
)()


def run_legal_diligence_adapter(state: DueDiligenceState) -> dict:
    """Parent adapter node: invokes private-schema subgraph and projects ONLY clean outputs."""
    private_out = LEGAL_PRIVATE_APP.invoke(
        {
            "target_name": state["company"],
            "raw_clauses": [],
            "internal_scratch_notes": "",
            "risk_score": 0,
            "red_flags": [],
        }
    )
    # Notice raw_clauses and internal_scratch_notes are NOT returned to parent state!
    return {
        "legal_risk_score": private_out["risk_score"],
        "legal_red_flags": private_out["red_flags"],
    }


# --- Pattern 3: Stateful Checkpointed Subgraph (checkpointer=True + interrupt) ---

class ComplianceSubState(TypedDict):
    """Subgraph state compiled with checkpointer=True for nested pause/resume."""

    company: str
    legal_risk_score: int
    compliance_decision: str


def evaluate_escalation(state: ComplianceSubState) -> dict:
    """Pause inside the subgraph via interrupt() if legal_risk_score >= 6."""
    if state["legal_risk_score"] < 6:
        return {"compliance_decision": "auto_cleared"}

    print(
        f"  [Subgraph: compliance (checkpointer=True)] Risk {state['legal_risk_score']}/10 >= 6 "
        "-> pausing via interrupt() inside subgraph!"
    )
    human = interrupt(
        {
            "gate": "ic_legal_signoff",
            "company": state["company"],
            "legal_risk_score": state["legal_risk_score"],
        }
    )
    verdict = "approved_with_escrow" if human.get("approved") else "blocked"
    print(f"  [Subgraph: compliance (checkpointer=True)] Resumed -> {verdict} ({human.get('reviewer')})")
    return {"compliance_decision": f"{verdict} by {human.get('reviewer', 'IC')}"}


def build_compliance_subgraph():
    """Compile with checkpointer=True so subgraph inherits parent MemorySaver & checkpoints."""
    sub = StateGraph(ComplianceSubState)
    sub.add_node("evaluate_escalation", evaluate_escalation)
    sub.add_edge(START, "evaluate_escalation")
    sub.add_edge("evaluate_escalation", END)
    return sub.compile(checkpointer=True)


# --- Parent Orchestrator ---

def draft_investment_memo(state: DueDiligenceState) -> dict:
    """Final parent node synthesizing shared + private + compliance subgraph outputs."""
    memo = (
        f"IC MEMO — {state['company']}\n"
        f"- Financials: {state['financial_summary']}\n"
        f"- Legal Risk: {state['legal_risk_score']}/10 | Flags: {state['legal_red_flags']}\n"
        f"- Compliance Gate: {state['compliance_decision']}"
    )
    return {"final_memo": memo}


def build_due_diligence_pipeline():
    parent = StateGraph(DueDiligenceState)
    parent.add_node("financials", build_financials_subgraph())
    parent.add_node("legal_diligence", run_legal_diligence_adapter)
    parent.add_node("compliance_gate", build_compliance_subgraph())
    parent.add_node("draft_memo", draft_investment_memo)

    parent.add_edge(START, "financials")
    parent.add_edge("financials", "legal_diligence")
    parent.add_edge("legal_diligence", "compliance_gate")
    parent.add_edge("compliance_gate", "draft_memo")
    parent.add_edge("draft_memo", END)
    return parent.compile(checkpointer=MemorySaver())


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 16-03: Subgraphs & Composition (Shared vs Private & checkpointer=True) ===\n")
    app = build_due_diligence_pipeline()
    config = {"configurable": {"thread_id": "dd-novapay-01"}}

    initial: DueDiligenceState = {
        "company": "NovaPay Inc.",
        "revenue_arr_m": 0.0,
        "financial_summary": "",
        "legal_risk_score": 0,
        "legal_red_flags": [],
        "compliance_decision": "",
        "final_memo": "",
    }

    print("--- Step 1: Run pipeline until checkpointer=True subgraph pauses ---")
    paused = app.invoke(initial, config=config)
    print(f"Parent interrupt captured: {paused.get('__interrupt__')}\n")

    # Inspect nested subgraph checkpoint state using subgraphs=True
    snap = app.get_state(config, subgraphs=True)
    print(f"Parent snapshot.next: {snap.next}")
    if snap.tasks and snap.tasks[0].state:
        sub_snap = snap.tasks[0].state
        print(f"Nested subgraph checkpoint next={sub_snap.next}, values={sub_snap.values}\n")

    # Verify private legal schema fields did NOT leak into parent state
    leaked = [k for k in ("raw_clauses", "internal_scratch_notes") if k in snap.values]
    print(f"Private schema leak check (should be []): {leaked}\n")

    print("--- Step 2: Resume inside the nested compliance subgraph ---")
    final_state = app.invoke(
        Command(resume={"approved": True, "reviewer": "general_counsel@acme.io"}),
        config=config,
    )
    print(f"\n{final_state['final_memo']}")


if __name__ == "__main__":
    main()
