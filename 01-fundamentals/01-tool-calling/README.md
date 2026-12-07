# Quest 1 · Tool Calling (`01-tool-calling`)

Teaches an LLM to bind to typed Python functions (`@tool`), emit structured `tool_calls`, execute them locally, and synthesize a final answer from `ToolMessage` observations.

## Files

- `main.py` — Binds `get_current_weather` to `gemini-2.5-flash` via `.bind_tools(...)`, runs a single tool-call turn, and returns the grounded answer.

## How to Run

```bash
python 01-fundamentals/01-tool-calling/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Given a user query and bound `@tool` schemas, decide whether a tool is needed, invoke it locally with validated arguments, and formulate a final response from its output.
2. **What Can Go Wrong:**
   - LLM hallucinates arguments or passes invalid types if docstrings/Pydantic fields are vague.
   - Code crashes if a tool raises an exception instead of returning a clean diagnostic error string.
3. **Success Criteria:**
   - Queries needing live/local data trigger the exact right tool; general queries answer directly without unnecessary tool calls.
