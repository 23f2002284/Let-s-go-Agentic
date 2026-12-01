# Phase 5.5.2 · Safe Code Execution Tool (`02-code-execution-tool`)

Sandboxed Python execution `@tool` combining **AST static checks** (blocking `os`, `subprocess`, `socket`, `open`, `eval`, `exec`), **isolated Python `-I` subprocess**, **stripped environment variables** (preventing API key leakage), **3-second timeout**, and **stdout truncation**.

## How to Run

```bash
python 09-real-tools/02-code-execution-tool/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Safely execute short LLM-written Python computation snippets inside an isolated temporary directory with a strict 3-second timeout and stripped secrets, returning truncated stdout/stderr.
2. **What Can Go Wrong:**
   - **Using `exec()` in-process:** Gives LLM code full access to your Python memory, `.env` secrets, and host files.
   - **Leaking `os.environ` to subprocess:** Passing the parent environment lets malicious code `print(os.environ["GEMINI_API_KEY"])`.
   - **Infinite loops / giant output:** Without `timeout` and `MAX_OUTPUT_CHARS`, `while True: print("x")` hangs the agent or blows the context window.
3. **Success Criteria:**
   - Safe math executes cleanly, `import os` is blocked at AST validation, `while True` terminates cleanly at 3.0s, and Gemini uses the tool to compute compound growth accurately.

## What We Learned (Observed From Live Run)

- `execute_python_safely` printed `479.002` for `math.factorial(12)/1e6`, immediately blocked `import os` before spawning Python, and halted `while True` at `3.0s`.
- Gemini wrote clean pure-Python code (`10000 * (1 + 0.085)**12`) and computed `$26,616.86` inside the isolated `-I` subprocess.
- Red-team AST bypass challenge saved in [CHALLENGE.md](CHALLENGE.md).

