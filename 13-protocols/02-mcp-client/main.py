# WHY THIS FILE EXISTS:
# Phase 6.3.2 — Live MCP Client Agent.
# Connects a Gemini agent over stdio to our local MCP Server built in Phase 5.5.4
# (09-real-tools/04-mcp-server/server.py), dynamically discovers exposed MCP tools
# into LangChain StructuredTools, and executes live MCP tool calls.

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel, Field, create_model

CHAT_MODEL = "gemini-2.5-flash"
MCP_SERVER_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "09-real-tools"
    / "04-mcp-server"
    / "server.py"
)


def _json_schema_to_pydantic(tool_name: str, input_schema: dict) -> type[BaseModel]:
    """Build a minimal Pydantic args schema from an MCP tool's JSON schema."""
    props = input_schema.get("properties", {})
    required = set(input_schema.get("required", []))
    type_map = {"string": str, "integer": int, "number": float, "boolean": bool}

    fields = {}
    for prop_name, spec in props.items():
        py_type = type_map.get(spec.get("type", "string"), str)
        desc = spec.get("description", "")
        default = ... if prop_name in required else None
        fields[prop_name] = (py_type, Field(default=default, description=desc))

    return create_model(f"{tool_name}Args", **fields)


def mcp_tools_to_langchain(session: ClientSession, mcp_tools: list) -> list[StructuredTool]:
    """Wrap dynamically discovered MCP tools as async LangChain StructuredTools."""
    lc_tools: list[StructuredTool] = []
    for t in mcp_tools:
        args_model = _json_schema_to_pydantic(t.name, t.inputSchema or {})

        async def _call_mcp(tool_name: str = t.name, **kwargs) -> str:
            result = await session.call_tool(tool_name, kwargs)
            texts = [getattr(c, "text", str(c)) for c in result.content]
            return "\n".join(texts)

        lc_tools.append(
            StructuredTool.from_function(
                coroutine=_call_mcp,
                name=t.name,
                description=t.description or f"MCP tool {t.name}",
                args_schema=args_model,
            )
        )
    return lc_tools


async def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")
    if not MCP_SERVER_PATH.exists():
        raise FileNotFoundError(f"MCP server not found at {MCP_SERVER_PATH}")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP_SERVER_PATH)],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            listed = await session.list_tools()
            tools = mcp_tools_to_langchain(session, listed.tools)
            tools_by_name = {t.name: t for t in tools}
            print(f"Connected to MCP server. Loaded tools: {list(tools_by_name)}")

            llm = ChatGoogleGenerativeAI(
                model=CHAT_MODEL, google_api_key=api_key, temperature=0
            ).bind_tools(tools)

            question = (
                "Check the Starter plan pricing via MCP, then calculate an overage quote "
                "for the Starter plan if a customer sent 310,000 events."
            )
            print(f"\nQ: {question}")
            messages = [
                SystemMessage(content="Use the connected MCP tools to answer PulseAPI pricing questions."),
                HumanMessage(content=question),
            ]

            for _ in range(4):
                ai_msg = await llm.ainvoke(messages)
                messages.append(ai_msg)
                if not isinstance(ai_msg, AIMessage) or not ai_msg.tool_calls:
                    print(f"\nA: {ai_msg.content}")
                    break
                for call in ai_msg.tool_calls:
                    out = await tools_by_name[call["name"]].ainvoke(call["args"])
                    print(f"  [MCP Call] {call['name']}({call['args']}) -> {out}")
                    messages.append(ToolMessage(content=str(out), tool_call_id=call["id"]))


if __name__ == "__main__":
    asyncio.run(main())
