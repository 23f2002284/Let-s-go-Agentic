import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import BaseModel, Field

load_dotenv()

LESSON_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = LESSON_DIR / "wire_approvals.sqlite3"
APPROVAL_THRESHOLD_USD = 10_000.0


class WireProposal(BaseModel):
    """Structured FinOps wire request extracted by the LLM."""

    recipient: str = Field(description="Legal payee or vendor name.")
    amount_usd: float = Field(description="Transfer amount in USD.")
    purpose: str = Field(description="Business justification or invoice/PO reference.")
    risk_reason: str = Field(description="Why this transfer needs review or is low risk.")


class WireState(TypedDict):
    """Persistent graph state stored in SQLite across process restarts."""

    raw_request: str
    recipient: str
    amount_usd: float
    purpose: str
    risk_reason: str
    status: str
    approver: str
    approval_note: str
    settlement_ref: str


def draft_wire(state: WireState) -> dict:
    """Node 1: Parse a natural-language FinOps prompt into a validated WireProposal."""
    print("[Process A | Node: draft_wire] Drafting structured wire proposal via Gemini...")
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    structured_llm = llm.with_structured_output(WireProposal)

    proposal = structured_llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a FinOps treasury analyst. Extract the wire transfer details "
                    "accurately and summarize any risk factors (new vendor, large amount, urgency)."
                )
            ),
            HumanMessage(content=state["raw_request"]),
        ]
    )

    print(
        f"  -> Drafted: ${proposal.amount_usd:,.2f} USD to '{proposal.recipient}' "
        f"({proposal.purpose})"
    )
    return {
        "recipient": proposal.recipient,
        "amount_usd": proposal.amount_usd,
        "purpose": proposal.purpose,
        "risk_reason": proposal.risk_reason,
        "status": "drafted",
    }


def human_approval(state: WireState) -> dict:
    """Node 2: Pause durably via interrupt() if the wire exceeds the threshold.

    Important LangGraph rule: When resumed with Command(resume=...), this node
    re-executes from line 1 up to interrupt(). Keep any side effects AFTER interrupt()!
    """
    if state["amount_usd"] <= APPROVAL_THRESHOLD_USD:
        print(
            f"[Node: human_approval] ${state['amount_usd']:,.2f} <= "
            f"${APPROVAL_THRESHOLD_USD:,.2f}; auto-approved."
        )
        return {
            "status": "approved",
            "approver": "policy-auto",
            "approval_note": "Within auto-approval limit.",
        }

    # Execution suspends here, saves checkpoint + payload to SQLite, and returns control.
    decision = interrupt(
        {
            "action": "approve_wire_transfer",
            "recipient": state["recipient"],
            "amount_usd": state["amount_usd"],
            "purpose": state["purpose"],
            "risk_reason": state["risk_reason"],
            "instructions": "Resume with {'approved': bool, 'approver': str, 'note': str}",
        }
    )

    approved = bool(decision.get("approved", False))
    approver = decision.get("approver", "unknown-approver")
    note = decision.get("note", "")

    print(
        f"[Process B | Node: human_approval] Resumed with approved={approved} "
        f"by {approver} ({note})"
    )
    return {
        "status": "approved" if approved else "rejected",
        "approver": approver,
        "approval_note": note,
    }


def route_after_approval(state: WireState) -> Literal["execute_wire", "cancel_wire"]:
    """Route to settlement or cancellation based on the human decision."""
    return "execute_wire" if state["status"] == "approved" else "cancel_wire"


def execute_wire(state: WireState) -> dict:
    """Node 3a: Execute the approved wire transfer."""
    ref = f"WIRE-{abs(hash((state['recipient'], state['amount_usd'], state['purpose']))) % 100000:05d}"
    print(
        f"[Node: execute_wire] Settled ${state['amount_usd']:,.2f} to {state['recipient']} "
        f"(ref={ref}, approver={state['approver']})"
    )
    return {"status": "settled", "settlement_ref": ref}


def cancel_wire(state: WireState) -> dict:
    """Node 3b: Cancel a rejected wire transfer cleanly."""
    print(
        f"[Node: cancel_wire] Cancelled wire of ${state['amount_usd']:,.2f} to "
        f"{state['recipient']} (rejected by {state['approver']}: {state['approval_note']})"
    )
    return {"status": "cancelled", "settlement_ref": "CANCELLED"}


def build_workflow() -> StateGraph:
    """Construct the FinOps wire-approval StateGraph (uncompiled)."""
    workflow = StateGraph(WireState)
    workflow.add_node("draft_wire", draft_wire)
    workflow.add_node("human_approval", human_approval)
    workflow.add_node("execute_wire", execute_wire)
    workflow.add_node("cancel_wire", cancel_wire)

    workflow.add_edge(START, "draft_wire")
    workflow.add_edge("draft_wire", "human_approval")
    workflow.add_conditional_edges(
        "human_approval",
        route_after_approval,
        {"execute_wire": "execute_wire", "cancel_wire": "cancel_wire"},
    )
    workflow.add_edge("execute_wire", END)
    workflow.add_edge("cancel_wire", END)
    return workflow


def run_request_phase(db_path: Path, thread_id: str, prompt: str) -> None:
    """Phase 1 (Process A): Start the graph until it pauses on interrupt() and exit."""
    print(f"\n=== [PID {os.getpid()}] Process A: Starting Wire Request (thread={thread_id}) ===")
    config = {"configurable": {"thread_id": thread_id}}
    workflow = build_workflow()

    with SqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        app = workflow.compile(checkpointer=checkpointer)
        result = app.invoke(
            {
                "raw_request": prompt,
                "recipient": "",
                "amount_usd": 0.0,
                "purpose": "",
                "risk_reason": "",
                "status": "new",
                "approver": "",
                "approval_note": "",
                "settlement_ref": "",
            },
            config=config,
        )

    interrupts = result.get("__interrupt__", [])
    if interrupts:
        print("Paused at durable interrupt! Payload saved to SQLite:")
        print(json.dumps(interrupts[0].value, indent=2))
        print(f"Process A (PID {os.getpid()}) exiting cleanly while waiting for human approval.")
    else:
        print(f"Completed without interrupt. Final status={result['status']}, ref={result['settlement_ref']}")


def run_resume_phase(
    db_path: Path,
    thread_id: str,
    approved: bool,
    approver: str,
    note: str,
) -> None:
    """Phase 2 (Process B): Brand-new OS process loads SQLite state and resumes via Command."""
    print(f"\n=== [PID {os.getpid()}] Process B: Resuming Thread '{thread_id}' From SQLite ===")
    config = {"configurable": {"thread_id": thread_id}}
    workflow = build_workflow()

    with SqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        app = workflow.compile(checkpointer=checkpointer)

        snapshot = app.get_state(config)
        print(f"Loaded checkpoint from disk -> next nodes: {snapshot.next}")
        if snapshot.tasks and snapshot.tasks[0].interrupts:
            pending = snapshot.tasks[0].interrupts[0].value
            print(
                f"Pending approval for ${pending['amount_usd']:,.2f} -> {pending['recipient']}"
            )

        final_state = app.invoke(
            Command(resume={"approved": approved, "approver": approver, "note": note}),
            config=config,
        )

    print(
        f"Process B finished -> status={final_state['status']}, "
        f"settlement_ref={final_state['settlement_ref']}"
    )


def run_full_demo() -> None:
    """Spawn genuine separate OS processes to prove durability across process restarts."""
    if DEFAULT_DB_PATH.exists():
        DEFAULT_DB_PATH.unlink()

    print("=== Lesson 04-03: Durable HITL with SqliteSaver & interrupt() ===", flush=True)
    print(f"SQLite checkpoint store: {DEFAULT_DB_PATH}", flush=True)

    # Scenario 1: High-value wire paused in Process A, approved later in Process B
    subprocess.run(
        [
            sys.executable,
            __file__,
            "--phase",
            "request",
            "--thread",
            "wire-finops-001",
            "--prompt",
            "Send a $48,500 USD wire to CloudScale Infra LLC for Q4 GPU cluster reservation (PO-4419).",
        ],
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            __file__,
            "--phase",
            "resume",
            "--thread",
            "wire-finops-001",
            "--decision",
            "approve",
            "--approver",
            "vp_finance@acme.io",
            "--note",
            "Verified signed PO-4419 in NetSuite.",
        ],
        check=True,
    )

    # Scenario 2: Suspicious urgent wire paused in Process C, rejected later in Process D
    subprocess.run(
        [
            sys.executable,
            __file__,
            "--phase",
            "request",
            "--thread",
            "wire-finops-002",
            "--prompt",
            "Urgent wire $19,200 USD to Unknown Offshore Consulting for immediate invoice settlement.",
        ],
        check=True,
    )
    subprocess.run(
        [
            sys.executable,
            __file__,
            "--phase",
            "resume",
            "--thread",
            "wire-finops-002",
            "--decision",
            "reject",
            "--approver",
            "controller@acme.io",
            "--note",
            "Unverified vendor; missing W-9 and PO.",
        ],
        check=True,
    )


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    parser = argparse.ArgumentParser(description="Durable FinOps HITL with SqliteSaver")
    parser.add_argument("--phase", choices=["demo", "request", "resume"], default="demo")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--thread", default="wire-finops-001")
    parser.add_argument("--prompt", default="")
    parser.add_argument("--decision", choices=["approve", "reject"], default="approve")
    parser.add_argument("--approver", default="vp_finance@acme.io")
    parser.add_argument("--note", default="Approved via CLI")
    args = parser.parse_args()

    if args.phase == "demo":
        run_full_demo()
    elif args.phase == "request":
        run_request_phase(args.db, args.thread, args.prompt)
    elif args.phase == "resume":
        run_resume_phase(
            args.db,
            args.thread,
            approved=(args.decision == "approve"),
            approver=args.approver,
            note=args.note,
        )


if __name__ == "__main__":
    main()
