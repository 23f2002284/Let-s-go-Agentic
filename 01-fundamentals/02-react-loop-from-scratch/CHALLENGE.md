# Challenge 01-02 · Loop-Detection Circuit Breaker & Safe Math AST

> **Domain:** SWE / Reliability · **Builds on:** [main.py](main.py)

## Why This Matters

In production, a single stuck ReAct agent repeating `search("foo")` 20 times in a row will silently drain tokens until `max_iterations` expires — and `eval()` in a calculator tool is a classic RCE hole.

## Your Mission

1. **Replace `eval()`** in `calculate` with a safe AST arithmetic evaluator (supporting only `+`, `-`, `*`, `/`, `**`, parentheses, and numeric literals — raising `ValueError` on anything else).
2. **Add Loop Detection:** Track `(tool_name, canonical_json_args)` seen in the current run. If the LLM attempts the exact same tool + args twice, intercept it and inject a `ToolMessage` forcing a different approach or graceful wrap-up.
3. **Graceful Max-Step Summary:** If `step > max_iterations`, make one final no-tools LLM call summarizing what was computed so far instead of printing a bare failure message.
