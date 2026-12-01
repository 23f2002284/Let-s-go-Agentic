# Challenge 5.9: Streaming Cancel / Timeout & SSE Adapter

> Saved for later — complete after finishing the core modules!

## Why This Matters

Real chat UIs expose streaming over **Server-Sent Events (SSE)** or WebSockets and must clean up cleanly if a client disconnects mid-stream.

## Your Mission

1. Wrap `stream_agent_turn` in an `async def iter_sse_events(app, question)` async generator that yields formatted SSE strings (`event: tool_start\ndata: ...\n\n` and `event: token\ndata: ...\n\n`).
2. Simulate a client disconnecting after receiving **5 tokens** (breaking out of the `async for` loop early) and handle `asyncio.CancelledError` / `GeneratorExit` cleanly without leaving dangling errors!
