# WHY THIS FILE EXISTS:
# Phase 5.5.4 — Automated Stdio Verification Client for server.py.
# Launches server.py as a subprocess over stdio, performs the MCP handshake,
# lists exposed tools, and invokes both tools to verify JSON-RPC round-trips.

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH = Path(__file__).resolve().parent / "server.py"


async def verify_mcp_server() -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
    )
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools_resp = await session.list_tools()
            tool_names = [t.name for t in tools_resp.tools]
            print(f"Discovered MCP tools ({len(tool_names)}): {tool_names}")
            assert set(tool_names) == {"get_plan_pricing", "calculate_overage_quote"}

            pricing = await session.call_tool("get_plan_pricing", {"plan_name": "starter"})
            print("Tool 1 output:", pricing.content[0].text)

            quote = await session.call_tool(
                "calculate_overage_quote",
                {"plan_name": "pro", "events_used": 2_450_000},
            )
            print("Tool 2 output:", quote.content[0].text)
            assert "total=$1049.00" in quote.content[0].text


if __name__ == "__main__":
    asyncio.run(verify_mcp_server())
