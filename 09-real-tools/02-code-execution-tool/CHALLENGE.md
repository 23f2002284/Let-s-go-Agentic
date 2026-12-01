# Challenge 5.15: Break Your Own AST Sandbox (Red-Team Bypass)

> Saved for later — complete after finishing the core modules!

## Why This Matters

An import blocklist alone is **never** a complete Python sandbox — Python has sneaky ways to reach builtins (`().__class__.__base__.__subclasses__()` or `getattr(__builtins__, "op" + "en")`)!

## Your Mission

1. Write a snippet that bypasses `check_code_safety` (for instance, using `__subclasses__()` or `importlib` tricks — wait, `importlib` isn't even in `BLOCKED_MODULES` yet!).
2. Upgrade `check_code_safety` from a **blocklist** to an **allowlist** (`ALLOWED_MODULES = {"math", "json", "statistics", "datetime", "collections", "itertools"}`) AND block dunder attribute access (`node.attr.startswith("__")`)!
3. Prove your red-team bypass now fails loudly!
