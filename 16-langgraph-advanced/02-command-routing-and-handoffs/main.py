from __future__ import annotations

import operator
import os
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"


class CustomsVerdict(BaseModel):
    """Structured export-control & HS classification decision."""

    cleared: bool = Field(description="True if cargo is routine commercial hardware; False if restricted/dual-use.")
    hs_code: str = Field(description="Harmonized tariff code or 'HOLD-EXPORT-CONTROL'.")
    reason: str = Field(description="Brief justification for clearance or compliance hold.")


class LogisticsState(TypedDict):
    """Shared state across parent logistics swarm and nested customs subgraph."""

    order_id: str
    item_description: str
    destination_country: str
    warehouse: str
    carrier_booking: str
    customs_status: str
    status: str
    audit_trail: Annotated[list[str], operator.add]


def inventory_agent(
    state: LogisticsState,
) -> Command[Literal["carrier_agent", "escalate_ops"]]:
    """Parent Node 1: Reserve stock and hand off directly to carrier_agent via Command."""
    desc = state["item_description"].lower()
    if "out_of_stock" in desc:
        print(f"[inventory_agent] Out of stock for {state['order_id']} -> escalating")
        return Command(
            goto="escalate_ops",
            update={
                "status": "backordered",
                "audit_trail": ["inventory_agent: stock unavailable -> escalate_ops"],
            },
        )

    warehouse = "RTM-EU-01" if state["destination_country"] in ("DE", "NL", "FR") else "ORD-US-02"
    print(f"[inventory_agent] Reserved '{state['item_description']}' at {warehouse} -> carrier_agent")
    return Command(
        goto="carrier_agent",
        update={
            "warehouse": warehouse,
            "status": "inventory_reserved",
            "audit_trail": [f"inventory_agent: reserved at {warehouse}"],
        },
    )


def carrier_agent(
    state: LogisticsState,
) -> Command[Literal["customs_clearance"]]:
    """Parent Node 2: Book freight carrier and hand off to nested customs_clearance subgraph."""
    booking = f"AIR-{state['warehouse']}-{state['order_id']}"
    print(f"[carrier_agent] Booked {booking} to {state['destination_country']} -> customs_clearance subgraph")
    return Command(
        goto="customs_clearance",
        update={
            "carrier_booking": booking,
            "status": "carrier_booked",
            "audit_trail": [f"carrier_agent: booked {booking}"],
        },
    )


# --- Nested Customs Clearance Subgraph ---

def inspect_customs_manifest(
    state: LogisticsState,
) -> Command[Literal["issue_customs_release"]]:
    """Subgraph Node 1: Classify cargo via Gemini; escalate to PARENT graph if restricted."""
    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(CustomsVerdict)
    verdict = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are an international trade compliance officer. "
                    "Routine commercial servers/laptops/cables -> cleared=True. "
                    "Anything mentioning 'export-controlled', 'encryption hardware', 'dual-use', "
                    "or 'sanctioned' -> cleared=False with hs_code='HOLD-EXPORT-CONTROL'."
                )
            ),
            HumanMessage(
                content=(
                    f"Order {state['order_id']} | Item: {state['item_description']} | "
                    f"Destination: {state['destination_country']}"
                )
            ),
        ]
    )

    if not verdict.cleared:
        print(
            f"  [Subgraph: inspect_customs_manifest] COMPLIANCE HOLD ({verdict.hs_code}) "
            "-> Command(graph=Command.PARENT, goto='escalate_ops')"
        )
        return Command(
            graph=Command.PARENT,
            goto="escalate_ops",
            update={
                "customs_status": f"HOLD ({verdict.hs_code}): {verdict.reason}",
                "audit_trail": [f"customs_subgraph: escalated hold ({verdict.hs_code}) to parent"],
            },
        )

    print(f"  [Subgraph: inspect_customs_manifest] Cleared HS={verdict.hs_code} -> issue_customs_release")
    return Command(
        goto="issue_customs_release",
        update={
            "customs_status": f"CLEARED ({verdict.hs_code})",
            "audit_trail": [f"customs_subgraph: manifest cleared ({verdict.hs_code})"],
        },
    )


def issue_customs_release(state: LogisticsState) -> Command:
    """Subgraph Node 2: Jump back to parent 'finalize_dispatch', forwarding subgraph state."""
    print(f"  [Subgraph: issue_customs_release] -> Command(graph=Command.PARENT, goto='finalize_dispatch')")
    return Command(
        graph=Command.PARENT,
        goto="finalize_dispatch",
        update={
            "customs_status": state["customs_status"],
            "audit_trail": [
                f"customs_subgraph: {state['customs_status']} & export release issued"
            ],
        },
    )


def build_customs_subgraph():
    """Compile the nested customs compliance subgraph."""
    sub = StateGraph(LogisticsState)
    sub.add_node("inspect_customs_manifest", inspect_customs_manifest)
    sub.add_node("issue_customs_release", issue_customs_release)
    sub.add_edge(START, "inspect_customs_manifest")
    return sub.compile()


def finalize_dispatch(state: LogisticsState) -> dict:
    """Parent Node 3a: Dispatch cleared shipment."""
    print(f"[finalize_dispatch] Order {state['order_id']} DISPATCHED ({state['carrier_booking']})")
    return {
        "status": "dispatched",
        "audit_trail": ["finalize_dispatch: handed to carrier"],
    }


def escalate_ops(state: LogisticsState) -> dict:
    """Parent Node 3b: Handle escalated holds from Inventory or nested Customs subgraph."""
    print(f"[escalate_ops] Order {state['order_id']} ESCALATED -> {state['customs_status']}")
    return {
        "status": "escalated_to_trade_compliance",
        "audit_trail": ["escalate_ops: routed to Trade Compliance desk"],
    }


def build_logistics_graph():
    """Compile the parent Supply-Chain Swarm with Command routing + Customs subgraph."""
    graph = StateGraph(LogisticsState)
    graph.add_node("inventory_agent", inventory_agent)
    graph.add_node("carrier_agent", carrier_agent)
    # Declare possible parent targets reachable via Command(graph=Command.PARENT)
    graph.add_node(
        "customs_clearance",
        build_customs_subgraph(),
        destinations=("finalize_dispatch", "escalate_ops"),
    )
    graph.add_node("finalize_dispatch", finalize_dispatch)
    graph.add_node("escalate_ops", escalate_ops)

    graph.add_edge(START, "inventory_agent")
    graph.add_edge("finalize_dispatch", END)
    graph.add_edge("escalate_ops", END)
    return graph.compile()


def run_case(app, order_id: str, item: str, dest: str) -> None:
    print(f"\n--- Shipment {order_id}: '{item}' -> {dest} ---")
    out = app.invoke(
        {
            "order_id": order_id,
            "item_description": item,
            "destination_country": dest,
            "warehouse": "",
            "carrier_booking": "",
            "customs_status": "",
            "status": "new",
            "audit_trail": [],
        }
    )
    print(f"Final status={out['status']} | customs={out['customs_status']}")
    print("Audit trail:")
    for step in out["audit_trail"]:
        print(f"  - {step}")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 16-02: Command(goto=..., update=...) & Command.PARENT ===")
    app = build_logistics_graph()

    run_case(app, "SHP-501", "12x Commercial Rackmount Ethernet Switches", "DE")
    run_case(app, "SHP-502", "4x Export-Controlled Dual-Use Cryptography Hardware Modules", "SG")


if __name__ == "__main__":
    main()
