"""AI-generated v5 PR — CONTAINS 3 SUBTLE TIME-TRAVEL FORKING BUGS."""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

UPSTREAM_CALLS: list[str] = []


class State(TypedDict, total=False):
    val: int
    status: str


def upstream(state: State) -> dict:
    UPSTREAM_CALLS.append("ran")
    return {"val": 999}


def decide(state: State) -> Command[Literal["ok_node", "bad_node"]]:
    if state.get("val", 0) < 100:
        return Command(goto="ok_node")
    return Command(goto="bad_node")


def ok_node(state: State) -> dict:
    return {"status": "ok"}


def bad_node(state: State) -> dict:
    return {"status": "bad"}


def build_app():
    g = StateGraph(State)
    g.add_node("upstream", upstream)
    g.add_node("decide", decide)
    g.add_node("ok_node", ok_node)
    g.add_node("bad_node", bad_node)
    g.add_edge(START, "upstream")
    g.add_edge("upstream", "decide")
    g.add_edge("ok_node", END)
    g.add_edge("bad_node", END)
    return g.compile(checkpointer=MemorySaver())


def rewind_and_fix(app, thread_id: str, new_val: int) -> dict:
    cfg = {"configurable": {"thread_id": thread_id}}
    _history = list(app.get_state_history(cfg))
    # BUG 1: Uses bare thread_id cfg (head!) instead of historical snapshot.config!
    # BUG 2: Wrong/missing as_node! (Should be as_node="upstream" so decide runs next!)
    forked_cfg = app.update_state(cfg, {"val": new_val}, as_node="decide")
    # BUG 3: Passes initial input dict instead of None -> restarts graph from START!
    return app.invoke({"val": new_val}, config=forked_cfg)
