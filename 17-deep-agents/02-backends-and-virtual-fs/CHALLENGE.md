# Challenge 17-02 · Enforce Read-Only `/src/`, Writable `/patches/`, Persistent `/memories/`

> **Domain:** Multi-Repo Refactoring Workspace · **Builds on:** [main.py](main.py)

## Why This Matters

In autonomous coding pipelines, you rarely want an agent mutating `/src/` directly before CI review—you want `/src/` readable for analysis, `/patches/` writable on disk for `.diff` / refactored output files, and `/memories/` persisted across threads for repo style rules.

## Your Mission

1. **Configure a 3-Route `CompositeBackend`:**
   - `/src/` -> `FilesystemBackend(root_dir=SRC_DIR, virtual_mode=True)` (read-only!)
   - `/patches/` -> `FilesystemBackend(root_dir=PATCHES_DIR, virtual_mode=True)` (read + write!)
   - `/memories/` -> `StoreBackend(namespace=lambda _rt: ("org", "refactor-rules"))`
2. **Configure `FilesystemPermission` Rules:**
   - `FilesystemPermission(operations=["write"], paths=["/src/**"], mode="deny")`
   - `FilesystemPermission(operations=["read", "write"], paths=["/patches/**"], mode="allow")`
3. **End-to-End Verification (`pytest` or script):**
   - Ask the agent to refactor `auth.py` and intentionally test writing directly to `/src/auth.py` first, then save the refactored version to `/patches/auth.py` and log the rule learned to `/memories/style.md`.
   - Assert on disk that `SRC_DIR/auth.py` is **byte-identical** to the original, `PATCHES_DIR/auth.py` exists and is valid Python, and a brand-new `thread_id` reads `/memories/style.md`.
