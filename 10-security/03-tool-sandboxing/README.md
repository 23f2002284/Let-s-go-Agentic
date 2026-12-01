# Phase 5.6.3 · Hardened Tool Sandboxing (`03-tool-sandboxing`)

Upgrades tool execution from a porous blocklist to an **allowlist-only AST validator** (blocking all `__dunder__` escapes and non-allowlisted imports like `importlib`), plus isolated `python -I` subprocess execution with stripped environment variables, recursion cap, 2s timeout, and 16 MiB peak memory check.

## How to Run

```bash
python 10-security/03-tool-sandboxing/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Enforce allowlist-only AST validation (`math`, `json`, `statistics`, `datetime`, `collections`, `itertools`), block `__dunder__` attribute traversal, and execute code inside an isolated subprocess bounded by time, recursion depth, and memory.
2. **What Can Go Wrong:**
   - **Blocklist bypasses:** Forgetting `importlib` or `().__class__.__base__.__subclasses__()` lets attackers escape blocklists.
   - **Unbounded RAM / CPU:** Without `timeout` and memory checks, `range(10**8)` or `while True` freezes or OOMs the host.
3. **Success Criteria:**
   - Safe math passes; `importlib`, `__subclasses__()`, `while True`, and >16 MiB allocations are all cleanly blocked.

## What We Learned (Observed From Live Run)

- Allowlist AST + dunder blocking stopped `import importlib` and `().__class__.__base__.__subclasses__()` before spawning Python.
- Subprocess timeout (`2.0s`) and `tracemalloc` peak memory guard (`81.1 MB > 16 MiB`) caught infinite loops and memory spikes deterministically.
- Container isolation challenge saved in [CHALLENGE.md](CHALLENGE.md).

