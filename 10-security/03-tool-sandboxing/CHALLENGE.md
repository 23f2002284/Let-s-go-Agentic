# Challenge 5.20: Container / OS-Level Isolation Plan

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Python AST + subprocess isolation stops casual escapes, **but** true untrusted multi-tenant execution needs OS/container boundaries (Docker `--network=none --read-only --memory=128m --cpus=0.5`, E2B, or Pyodide/WASM).
2. Add a `run_docker_sandbox(code: str)` adapter function in `10-security/03-tool-sandboxing/main.py` (with graceful fallback if Docker isn't running locally) and document the exact flags needed to prevent network exfiltration and disk persistence!
