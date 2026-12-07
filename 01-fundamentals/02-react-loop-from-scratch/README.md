# Quest 2 · ReAct Loop From Scratch (`02-react-loop-from-scratch`)

Implements the classic **Reason + Act + Observe** loop (`Thought → Action → Observation`) from scratch using a bounded `while step <= max_iterations` loop and `calculate` tool.

## Files

- `main.py` — Multi-step reasoning agent that chains tool calls across iterations until no more `tool_calls` are emitted or `max_iterations` is reached.

## How to Run

```bash
python 01-fundamentals/02-react-loop-from-scratch/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Solve multi-step queries iteratively by alternating LLM reasoning with local tool execution until a verified final answer is produced.
2. **What Can Go Wrong:**
   - Unbounded loops burn API budget when a tool repeatedly fails or the model gets stuck repeating the same call.
   - Using `eval()` on untrusted expressions creates an immediate code-execution vulnerability.
3. **Success Criteria:**
   - Intermediate tool outputs are appended as `ToolMessage` with matching `tool_call_id` and fed cleanly into subsequent reasoning steps.
