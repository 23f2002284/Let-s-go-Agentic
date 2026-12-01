# Phase 6.3.2 · MCP Client Agent (`02-mcp-client`)

Connects a **Google Gemini** agent over stdio to the local **FastMCP server** built in [09-real-tools/04-mcp-server](../../09-real-tools/04-mcp-server/server.py), dynamically converts discovered MCP JSON schemas into LangChain `StructuredTool`s, and invokes live MCP tools to answer pricing & overage queries.

## How to Run

```bash
python 13-protocols/02-mcp-client/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Discover tools dynamically from an external MCP server over stdio, wrap them as typed `StructuredTool`s without hardcoding their signatures in the client, and run a multi-step Gemini agent loop against them.
2. **What Can Go Wrong:**
   - **Coupled tool definitions:** Hardcoding server tool schemas inside the client breaks whenever the server adds/updates a tool.
   - **Leaking async closure bug:** Defining `async def _call_mcp` inside a loop without `tool_name=t.name` default binding causes every tool to invoke the *last* loop tool!
3. **Success Criteria:**
   - Client discovers `['get_plan_pricing', 'calculate_overage_quote']` dynamically and Gemini calls both over stdio to quote `$149.00` total (`$29 + $120`) for 310,000 Starter events.

## What We Learned (Observed From Live Run)

- Dynamic JSON-Schema-to-Pydantic wrapping let the client adopt `server.py`'s tools at runtime without hardcoding any server tool signatures.
- Gemini chained both stdio MCP calls (`get_plan_pricing` → `calculate_overage_quote`) and returned the exact `$149.00` quote.
- Multi-server MCP aggregator challenge saved in [CHALLENGE.md](CHALLENGE.md).

