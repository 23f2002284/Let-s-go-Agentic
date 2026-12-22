"""AI-generated v6 PR — CONTAINS 3 SUBTLE SUBGRAPH & COMMAND.PARENT BUGS."""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


# BUG 3: Sharing the parent schema directly causes parent `audit_log` entries
# passed into the subgraph to be returned back into `operator.add` (DOUBLED!).
class SharedState(TypedDict, total=False):
    fail: bool
    status: str
    audit_log: Annotated[list[dict[str, Any]], operator.add]


def sub_work(state: SharedState) -> Command:
    if state.get("fail"):
        # BUG 2: Missing graph=Command.PARENT — cannot reach parent node 'escalate'!
        return Command(
            goto="escalate",
            update={"audit_log": [{"step": "sub.failed"}]},
        )
    return Command(
        goto=END,
        update={"status": "sub_ok", "audit_log": [{"step": "sub.ok"}]},
    )


def build_subgraph():
    sub = StateGraph(SharedState)
    sub.add_node("sub_work", sub_work)
    sub.add_edge(START, "sub_work")
    # BUG 1: Compiling subgraph with its own MemorySaver breaks parent checkpointer inheritance!
    return sub.compile(checkpointer=MemorySaver())


def parent_start(state: SharedState) -> dict:
    return {"audit_log": [{"step": "parent.start"}]}


def escalate(state: SharedState) -> dict:
    return {"status": "escalated", "audit_log": [{"step": "parent.escalate"}]}


def build_app(checkpointer=None):
    g = StateGraph(SharedState)
    g.add_node("parent_start", parent_start)
    g.add_node("sub", build_subgraph())
    g.add_node("escalate", escalate)
    g.add_edge(START, "parent_start")
    g.add_edge("parent_start", "sub")
    g.add_edge("sub", END)
    g.add_edge("escalate", END)
    return g.compile(checkpointer=checkpointer)
