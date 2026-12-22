"""Graph builder for ClaimFlow Desk (v0 starter skeleton)."""

from __future__ import annotations

from langgraph.graph import StateGraph


def build_graph() -> StateGraph:
    """Build (uncompiled) ClaimFlow Desk v0 StateGraph with input/output schemas."""
    raise NotImplementedError(
        "TODO(v0): Construct StateGraph(ClaimState, input_schema=ClaimInput, output_schema=ClaimOutput) "
        "and wire START -> parse_claim -> draft_decision -> END."
    )


def build_app():
    """Compile and return the runnable ClaimFlow Desk graph."""
    return build_graph().compile()
