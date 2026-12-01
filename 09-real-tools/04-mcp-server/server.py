# WHY THIS FILE EXISTS:
# Phase 5.5.4 — Local MCP (Model Context Protocol) Server.
# Exposes 2 PulseAPI tools (get_plan_pricing, calculate_overage_quote) over stdio
# JSON-RPC using FastMCP. NOTE: Never print() to stdout inside a stdio MCP server
# because stdout carries the JSON-RPC protocol frames.

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pulseapi-mcp-server")

PLANS: dict[str, dict[str, float | int]] = {
    "free": {"monthly_usd": 0, "included_events": 10_000, "overage_rate": 0.002},
    "starter": {"monthly_usd": 29, "included_events": 250_000, "overage_rate": 0.002},
    "pro": {"monthly_usd": 149, "included_events": 2_000_000, "overage_rate": 0.002},
}


@mcp.tool()
def get_plan_pricing(plan_name: str) -> str:
    """Look up monthly base price, included event quota, and overage rate for a PulseAPI plan."""
    key = plan_name.strip().lower()
    plan = PLANS.get(key)
    if plan is None:
        return f"Unknown plan '{plan_name}'. Available plans: {', '.join(PLANS)}"
    return (
        f"Plan '{key}': ${plan['monthly_usd']}/mo, "
        f"includes {plan['included_events']:,} events, "
        f"overage ${plan['overage_rate']}/event."
    )


@mcp.tool()
def calculate_overage_quote(plan_name: str, events_used: int) -> str:
    """Calculate total monthly PulseAPI bill (base price + event overages) for a given usage."""
    if events_used < 0:
        raise ValueError("events_used must be >= 0.")
    key = plan_name.strip().lower()
    plan = PLANS.get(key)
    if plan is None:
        return f"Unknown plan '{plan_name}'. Available plans: {', '.join(PLANS)}"

    overage_events = max(0, events_used - int(plan["included_events"]))
    overage_usd = round(overage_events * float(plan["overage_rate"]), 2)
    total_usd = round(float(plan["monthly_usd"]) + overage_usd, 2)
    return (
        f"Quote for {key} @ {events_used:,} events: "
        f"base=${plan['monthly_usd']:.2f} + overage=${overage_usd:.2f} "
        f"({overage_events:,} extra events) = total=${total_usd:.2f}"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
