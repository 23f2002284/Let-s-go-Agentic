import hashlib
import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Callable, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

load_dotenv()

LESSON_DIR = Path(__file__).resolve().parent
LEDGER_DB_PATH = LESSON_DIR / "saga_ledger.sqlite3"


def make_idempotency_key(order_id: str, step: str, payload: dict[str, Any]) -> str:
    """Derive a deterministic idempotency key from business identity, never uuid4()."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(f"{order_id}:{step}:{canonical}".encode("utf-8")).hexdigest()[:12]
    return f"{order_id}:{step}:{digest}"


class IdempotencyLedger:
    """Durable SQLite ledger ensuring every side-effecting key executes at most once."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS idempotency_ledger (
                    idempotency_key TEXT PRIMARY KEY,
                    step_name TEXT NOT NULL,
                    response_json TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def execute_once(
        self,
        idempotency_key: str,
        step_name: str,
        fn: Callable[[], dict[str, Any]],
    ) -> dict[str, Any]:
        """Return cached receipt if key exists; otherwise run fn() and record atomically."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT response_json FROM idempotency_ledger WHERE idempotency_key = ?",
                (idempotency_key,),
            ).fetchone()
            if row is not None:
                cached = json.loads(row[0])
                cached["replayed"] = True
                return cached

            result = fn()
            conn.execute(
                """
                INSERT INTO idempotency_ledger (idempotency_key, step_name, response_json)
                VALUES (?, ?, ?)
                """,
                (idempotency_key, step_name, json.dumps(result)),
            )
            conn.commit()
            result["replayed"] = False
            return result


class FulfillmentGateway:
    """Simulated warehouse, payment, and carrier APIs with exact side-effect counters."""

    def __init__(self) -> None:
        self.stock: dict[str, int] = {"GPU-RACK-A1": 5, "EDGE-NODE-B2": 10}
        self.net_charged_usd: float = 0.0
        self.charge_calls: int = 0
        self.refund_calls: int = 0
        self.reserve_calls: int = 0
        self.release_calls: int = 0
        self.shipments: list[dict[str, Any]] = []

    def reserve_inventory(self, order_id: str, sku: str, qty: int) -> dict[str, Any]:
        self.reserve_calls += 1
        available = self.stock.get(sku, 0)
        if available < qty:
            raise RuntimeError(f"Insufficient stock for {sku}: requested {qty}, available {available}")
        self.stock[sku] = available - qty
        return {"reservation_id": f"RES-{order_id}", "sku": sku, "qty": qty}

    def release_inventory(self, reservation_id: str, sku: str, qty: int) -> dict[str, Any]:
        self.release_calls += 1
        self.stock[sku] = self.stock.get(sku, 0) + qty
        return {"released_reservation_id": reservation_id, "sku": sku, "qty": qty}

    def charge_payment(self, order_id: str, amount_usd: float) -> dict[str, Any]:
        self.charge_calls += 1
        self.net_charged_usd += amount_usd
        return {"payment_id": f"PAY-{order_id}", "amount_usd": amount_usd}

    def refund_payment(self, payment_id: str, amount_usd: float) -> dict[str, Any]:
        self.refund_calls += 1
        self.net_charged_usd -= amount_usd
        return {"refund_id": f"REF-{payment_id}", "amount_usd": amount_usd}

    def schedule_shipment(self, order_id: str, shipping_zone: str) -> dict[str, Any]:
        if shipping_zone.upper() == "EMBARGOED-ZONE":
            raise RuntimeError(f"Carrier rejected shipment: '{shipping_zone}' is unserviceable.")
        shipment = {"tracking_id": f"TRK-{order_id}", "shipping_zone": shipping_zone}
        self.shipments.append(shipment)
        return shipment


class ParsedOrder(BaseModel):
    """Structured order details extracted from an incoming fulfillment request."""

    order_id: str = Field(description="Order identifier like ORD-1001.")
    sku: str = Field(description="Exact SKU code (GPU-RACK-A1 or EDGE-NODE-B2).")
    quantity: int = Field(description="Positive integer quantity.")
    amount_usd: float = Field(description="Order total in USD.")
    shipping_zone: str = Field(description="Destination zone such as US-WEST or EMBARGOED-ZONE.")


class SagaState(TypedDict):
    """LangGraph state carrying the forward execution log and Saga compensation stack."""

    raw_request: str
    order_id: str
    sku: str
    quantity: int
    amount_usd: float
    shipping_zone: str
    compensation_stack: list[dict[str, Any]]
    rollback_log: list[str]
    error: str
    status: str


GATEWAY = FulfillmentGateway()
LEDGER: IdempotencyLedger | None = None


def parse_order(state: SagaState) -> dict:
    """Node 1: Extract structured order fields with Gemini."""
    print("[Node: parse_order] Extracting fulfillment order via Gemini...")
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash").with_structured_output(ParsedOrder)
    parsed = llm.invoke(
        [
            SystemMessage(
                content=(
                    "Extract the e-commerce fulfillment order exactly. "
                    "Valid SKUs: GPU-RACK-A1, EDGE-NODE-B2. Preserve shipping_zone literally."
                )
            ),
            HumanMessage(content=state["raw_request"]),
        ]
    )
    print(
        f"  -> {parsed.order_id}: {parsed.quantity}x {parsed.sku} "
        f"(${parsed.amount_usd:,.2f}) -> {parsed.shipping_zone}"
    )
    return {
        "order_id": parsed.order_id,
        "sku": parsed.sku,
        "quantity": parsed.quantity,
        "amount_usd": parsed.amount_usd,
        "shipping_zone": parsed.shipping_zone,
        "status": "parsed",
    }


def reserve_inventory_node(state: SagaState) -> dict:
    """Node 2: Idempotently reserve warehouse inventory and push compensation step."""
    assert LEDGER is not None
    payload = {"sku": state["sku"], "qty": state["quantity"]}
    key = make_idempotency_key(state["order_id"], "reserve_inventory", payload)
    try:
        receipt = LEDGER.execute_once(
            key,
            "reserve_inventory",
            lambda: GATEWAY.reserve_inventory(state["order_id"], state["sku"], state["quantity"]),
        )
        print(
            f"[Node: reserve_inventory] Reserved {receipt['reservation_id']} "
            f"(replayed={receipt['replayed']}, stock[{state['sku']}]={GATEWAY.stock[state['sku']]})"
        )
        stack = list(state["compensation_stack"])
        stack.append(
            {
                "action": "release_inventory",
                "reservation_id": receipt["reservation_id"],
                "sku": state["sku"],
                "qty": state["quantity"],
            }
        )
        return {"compensation_stack": stack, "status": "inventory_reserved"}
    except Exception as exc:
        print(f"[Node: reserve_inventory] FAILED: {exc}")
        return {"error": str(exc), "status": "failed"}


def charge_payment_node(state: SagaState) -> dict:
    """Node 3: Idempotently charge payment and push refund onto the Saga stack."""
    assert LEDGER is not None
    payload = {"amount_usd": state["amount_usd"]}
    key = make_idempotency_key(state["order_id"], "charge_payment", payload)
    try:
        receipt = LEDGER.execute_once(
            key,
            "charge_payment",
            lambda: GATEWAY.charge_payment(state["order_id"], state["amount_usd"]),
        )
        print(
            f"[Node: charge_payment] Charged ${state['amount_usd']:,.2f} "
            f"({receipt['payment_id']}, replayed={receipt['replayed']}, key={key})"
        )
        stack = list(state["compensation_stack"])
        stack.append(
            {
                "action": "refund_payment",
                "payment_id": receipt["payment_id"],
                "amount_usd": state["amount_usd"],
            }
        )
        return {"compensation_stack": stack, "status": "payment_charged"}
    except Exception as exc:
        print(f"[Node: charge_payment] FAILED: {exc}")
        return {"error": str(exc), "status": "failed"}


def schedule_shipment_node(state: SagaState) -> dict:
    """Node 4: Schedule carrier pickup; on failure, trigger reverse Saga compensation."""
    assert LEDGER is not None
    payload = {"shipping_zone": state["shipping_zone"]}
    key = make_idempotency_key(state["order_id"], "schedule_shipment", payload)
    try:
        receipt = LEDGER.execute_once(
            key,
            "schedule_shipment",
            lambda: GATEWAY.schedule_shipment(state["order_id"], state["shipping_zone"]),
        )
        print(
            f"[Node: schedule_shipment] Scheduled {receipt['tracking_id']} "
            f"to {receipt['shipping_zone']}"
        )
        return {"status": "fulfilled"}
    except Exception as exc:
        print(f"[Node: schedule_shipment] FAILED -> triggering Saga rollback: {exc}")
        return {"error": str(exc), "status": "rolling_back"}


def compensate_saga_node(state: SagaState) -> dict:
    """Node 5: Execute compensating actions in reverse LIFO order, idempotently."""
    assert LEDGER is not None
    rollback_log = list(state["rollback_log"])
    stack = list(state["compensation_stack"])

    print("[Node: compensate_saga] Running reverse LIFO compensating actions...")
    while stack:
        comp = stack.pop()
        action = comp["action"]
        key = make_idempotency_key(state["order_id"], action, comp)

        if action == "refund_payment":
            receipt = LEDGER.execute_once(
                key,
                action,
                lambda c=comp: GATEWAY.refund_payment(c["payment_id"], c["amount_usd"]),
            )
            msg = f"Refunded ${comp['amount_usd']:,.2f} ({receipt['refund_id']}, replayed={receipt['replayed']})"
        elif action == "release_inventory":
            receipt = LEDGER.execute_once(
                key,
                action,
                lambda c=comp: GATEWAY.release_inventory(c["reservation_id"], c["sku"], c["qty"]),
            )
            msg = f"Released {comp['qty']}x {comp['sku']} ({receipt['released_reservation_id']}, replayed={receipt['replayed']})"
        else:
            msg = f"Unknown compensation {action}"

        print(f"  <- {msg}")
        rollback_log.append(msg)

    return {"compensation_stack": stack, "rollback_log": rollback_log, "status": "rolled_back"}


def route_or_rollback(next_node: str) -> Callable[[SagaState], str]:
    """Advance to next_node unless an error occurred, in which case roll back."""

    def _router(state: SagaState) -> str:
        if state.get("error"):
            return "compensate_saga"
        return next_node

    return _router


def build_saga_graph():
    """Compile the E-Commerce Saga fulfillment workflow."""
    graph = StateGraph(SagaState)
    graph.add_node("parse_order", parse_order)
    graph.add_node("reserve_inventory", reserve_inventory_node)
    graph.add_node("charge_payment", charge_payment_node)
    graph.add_node("schedule_shipment", schedule_shipment_node)
    graph.add_node("compensate_saga", compensate_saga_node)

    graph.add_edge(START, "parse_order")
    graph.add_edge("parse_order", "reserve_inventory")
    graph.add_conditional_edges(
        "reserve_inventory",
        route_or_rollback("charge_payment"),
        {"charge_payment": "charge_payment", "compensate_saga": "compensate_saga"},
    )
    graph.add_conditional_edges(
        "charge_payment",
        route_or_rollback("schedule_shipment"),
        {"schedule_shipment": "schedule_shipment", "compensate_saga": "compensate_saga"},
    )
    graph.add_conditional_edges(
        "schedule_shipment",
        route_or_rollback("__end__"),
        {"__end__": END, "compensate_saga": "compensate_saga"},
    )
    graph.add_edge("compensate_saga", END)
    return graph.compile()


def initial_state(raw_request: str) -> SagaState:
    return {
        "raw_request": raw_request,
        "order_id": "",
        "sku": "",
        "quantity": 0,
        "amount_usd": 0.0,
        "shipping_zone": "",
        "compensation_stack": [],
        "rollback_log": [],
        "error": "",
        "status": "new",
    }


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    global LEDGER
    if LEDGER_DB_PATH.exists():
        LEDGER_DB_PATH.unlink()
    LEDGER = IdempotencyLedger(LEDGER_DB_PATH)

    app = build_saga_graph()

    print("=== Lesson 04-04: Idempotency Keys & Saga Compensating Rollbacks ===")
    print(f"Initial gateway state -> stock={GATEWAY.stock}, net_charged=${GATEWAY.net_charged_usd:,.2f}\n")

    # Scenario 1: Happy path + duplicate retry replay test
    print("--- Scenario 1: Happy Path + Duplicate Retry Idempotency ---")
    res1 = app.invoke(
        initial_state("Fulfill order ORD-1001 for 2 units of GPU-RACK-A1 totaling $3,200 USD to US-WEST.")
    )
    print(f"Scenario 1 status={res1['status']}, charge_calls={GATEWAY.charge_calls}")

    print("\nSimulating network timeout retry of charge_payment for ORD-1001...")
    retry_key = make_idempotency_key("ORD-1001", "charge_payment", {"amount_usd": res1["amount_usd"]})
    replayed_receipt = LEDGER.execute_once(
        retry_key,
        "charge_payment",
        lambda: GATEWAY.charge_payment("ORD-1001", res1["amount_usd"]),
    )
    print(
        f"Retry receipt -> replayed={replayed_receipt['replayed']}, "
        f"payment_id={replayed_receipt['payment_id']}, "
        f"gateway.charge_calls={GATEWAY.charge_calls} (still 1!)"
    )

    # Scenario 2: Partial failure at Step 3 triggers reverse Saga rollback
    print("\n--- Scenario 2: Step 3 Failure + Reverse Saga Compensation ---")
    res2 = app.invoke(
        initial_state("Fulfill order ORD-1002 for 3 units of EDGE-NODE-B2 totaling $1,500 USD to EMBARGOED-ZONE.")
    )
    print(f"Scenario 2 status={res2['status']}, rollback_steps={len(res2['rollback_log'])}")

    print("\n=== Final Gateway Audit ===")
    print(f"Stock remaining: {GATEWAY.stock} (EDGE-NODE-B2 restored to 10; GPU-RACK-A1 at 3)")
    print(f"Net charged USD: ${GATEWAY.net_charged_usd:,.2f} (only ORD-1001 $3,200 remains)")
    print(
        f"Counters: reserve={GATEWAY.reserve_calls}, release={GATEWAY.release_calls}, "
        f"charge={GATEWAY.charge_calls}, refund={GATEWAY.refund_calls}"
    )


if __name__ == "__main__":
    main()
