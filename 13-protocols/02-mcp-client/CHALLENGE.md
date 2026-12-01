# Challenge 6.8: Multi-Server MCP Aggregator

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Create a second tiny MCP server (`notes_server.py`) exposing `save_quote_note(filename, text)`.
2. Update `13-protocols/02-mcp-client/main.py` using `contextlib.AsyncExitStack` to connect to **both** MCP servers simultaneously, namespace colliding tool names if any, and let one Gemini agent call tools across both servers in a single conversation!
