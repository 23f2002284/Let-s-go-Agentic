"""Capstone Audit — Vendor Security Onboarding Graph (NO HINTS!).

Contains 6 subtle production LangGraph bugs spanning v0 through v7.
Read carefully before running test_capstone.py.
"""

from __future__ import annotations

import operator
from dataclasses import dataclass
from typing import Annotated, Any, Literal, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command, RetryPolicy, Send, interrupt

SIDE_EFFECTS: list[str] = []
PROVISION_ATTEMPTS = 0
SCREENING_CALLS = 0


@dataclass
class OnboardingContext:
    tenant_id: str


class WorkerInput(TypedDict):
    check: str


class OnboardingState(TypedDict, total=False):
    vendor_id: str
    checks: list[str]
    fail_provision: bool
    last_check: str
    check_results: Annotated[list[str], operator.add]
    audit_log: list[dict[str, Any]]
    vendor_flagged: bool
    status: str
    approved: bool


def fan_out_checks(state: OnboardingState) -> list[Send]:
    global SCREENING_CALLS
    SCREENING_CALLS += 1
    checks = state.get("checks", [])
    return [Send("run_check", {"check": c}) for c in checks]


def run_check(worker_input: WorkerInput) -> dict:
    return {
        "last_check": worker_input["check"],
        "check_results": [f"passed:{worker_input['check']}"],
        "audit_log": [{"step": f"check:{worker_input['check']}"}],
    }


def security_memory(state: OnboardingState, runtime: Runtime[OnboardingContext]) -> dict:
    ns = ("vendors",)
    key = state.get("vendor_id", "")
    item = runtime.store.get(ns, key)
    flagged = bool(item.value.get("flagged", False)) if item else False
    return {"vendor_flagged": flagged}


def approval_gate(state: OnboardingState, runtime: Runtime[OnboardingContext]) -> dict:
    SIDE_EFFECTS.append(f"ticket_created:{state.get('vendor_id')}")
    decision = interrupt({"vendor_id": state.get("vendor_id")})
    approved = bool(decision.get("approved", False))
    if not approved:
        runtime.store.put(("vendors",), state.get("vendor_id", ""), {"flagged": True})
    return {"approved": approved, "status": "approved" if approved else "rejected"}


def provision_sub_step(state: OnboardingState) -> Command:
    global PROVISION_ATTEMPTS
    PROVISION_ATTEMPTS += 1
    if state.get("fail_provision") and PROVISION_ATTEMPTS == 1:
        raise ConnectionError("Temporary drop AFTER SaaS app already created")
    if state.get("fail_provision"):
        return Command(goto="manual_it_ops", update={"status": "needs_it_ops"})
    return Command(goto=END, update={"status": "provisioned"})


def build_provision_subgraph():
    sub = StateGraph(OnboardingState)
    sub.add_node(
        "provision_sub_step",
        provision_sub_step,
        retry_policy=RetryPolicy(max_attempts=2, initial_interval=0.01, jitter=False),
    )
    sub.add_edge(START, "provision_sub_step")
    return sub.compile(checkpointer=MemorySaver())


def route_after_approval(state: OnboardingState) -> Literal["provision", "reject_done"]:
    return "provision" if state.get("approved") else "reject_done"


def reject_done(state: OnboardingState) -> dict:
    state["status"] = "rejected_final"
    return {}


def manual_it_ops(state: OnboardingState) -> dict:
    return {"status": "manual_it_ops", "audit_log": [{"step": "manual_it_ops"}]}


def build_app(checkpointer=None, store=None):
    g = StateGraph(OnboardingState, context_schema=OnboardingContext)
    g.add_node("run_check", run_check)
    g.add_node("security_memory", security_memory)
    g.add_node("approval_gate", approval_gate)
    g.add_node("provision", build_provision_subgraph())
    g.add_node("reject_done", reject_done)
    g.add_node("manual_it_ops", manual_it_ops)

    g.add_conditional_edges(START, fan_out_checks, ["run_check"])
    g.add_edge("run_check", "security_memory")
    g.add_edge("security_memory", "approval_gate")
    g.add_conditional_edges(
        "approval_gate",
        route_after_approval,
        {"provision": "provision", "reject_done": "reject_done"},
    )
    g.add_edge("provision", END)
    g.add_edge("reject_done", END)
    g.add_edge("manual_it_ops", END)
    return g.compile(
        checkpointer=checkpointer or MemorySaver(),
        store=store or InMemoryStore(),
    )
