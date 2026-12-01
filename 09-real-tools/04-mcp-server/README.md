# Phase 5.5.4 · Local MCP Server (`04-mcp-server`)

A real **Model Context Protocol (MCP)** server built with `mcp.server.fastmcp.FastMCP`, exposing `get_plan_pricing` and `calculate_overage_quote` over stdio JSON-RPC, paired with an automated client verifier (`verify_server.py`). *(In Phase 6.3.2, `13-protocols/02-mcp-client/` connects a full Gemini agent to this server!)*

## How to Run

Verify the server end-to-end over stdio:
```bash
python 09-real-tools/04-mcp-server/verify_server.py
```

## Senior Engineer Contract

1. **Job Contract:** Expose 2 typed PulseAPI tools (`get_plan_pricing`, `calculate_overage_quote`) via `FastMCP` over stdio transport, and verify tool discovery + invocation through an MCP `ClientSession`.
2. **What Can Go Wrong:**
   - **Corrupting stdout:** Any `print(...)` inside a stdio MCP server breaks JSON-RPC framing — logs must go to `stderr` only.
   - **Vague tool docstrings/schemas:** MCP clients forward your tool name, docstring, and parameter types straight to the LLM.
   - **Blocking event loop:** Synchronous blocking calls inside async handlers stall concurrent requests.
3. **Success Criteria:**
   - `verify_server.py` connects over stdio, discovers both tools, and verifies `"total=$1049.00"` for `pro` @ `2,450,000` events.

## What We Learned (Observed From Live Run)

- `FastMCP` handled `ListToolsRequest` and both `CallToolRequest` calls cleanly over stdio JSON-RPC in one round-trip, returning exact pricing (`$29/mo`) and computed quotes (`total=$1049.00`).
- Keeping `stdout` strictly clean for JSON-RPC frames (`FastMCP` logs to `stderr`) prevented framing corruption.
- GitHub Repo Agent challenge saved in [CHALLENGE.md](CHALLENGE.md).

