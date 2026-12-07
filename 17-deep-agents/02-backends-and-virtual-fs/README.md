# Lesson 17-02 · Backends, Virtual Filesystems & `FilesystemPermission`

> **Domain:** Multi-Repo Refactoring Workspace · **Concepts:** `StateBackend`, `FilesystemBackend(virtual_mode=True)`, `StoreBackend`, `CompositeBackend`, VFS Tools (`ls`, `glob`, `grep`, `read_file`, `write_file`, `edit_file`), `FilesystemPermission`

Demonstrates DeepAgents' pluggable **Virtual Filesystem (VFS)** architecture. Using `CompositeBackend`, one agent sees a single unified path tree where different folders route to completely different storage semantics:
- `/scratch/...` (`StateBackend`): Ephemeral, per-thread state (disappears in new `thread_id`s).
- `/repo/...` (`FilesystemBackend(virtual_mode=True)`): Real disk workspace sandboxed to `root_dir`, protected read-only via `FilesystemPermission(operations=["write"], paths=["/repo/**"], mode="deny")`.
- `/memories/...` (`StoreBackend`): Persistent across threads via `BaseStore` (`InMemoryStore`).

## Files

- `main.py` — Seeds a `workspace_repo/` directory (`auth.py`, `billing.py`), mounts `CompositeBackend`, proves `FilesystemPermission` blocks writes to `/repo/**`, writes `/scratch/draft.md` + `/memories/conventions.md` in Thread 1, and proves Thread 2 recalls `/memories/conventions.md` while `/scratch/draft.md` is gone.
- `CHALLENGE.md` — Unsolved follow-up challenge enforcing read-only `/src/`, writable `/patches/`, and persistent `/memories/`.

## How to Run

```bash
python 17-deep-agents/02-backends-and-virtual-fs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Mount `StateBackend`, `FilesystemBackend(virtual_mode=True)`, and `StoreBackend` behind `CompositeBackend`, protect `/repo/**` with `FilesystemPermission`, and verify per-thread vs cross-thread persistence across two `thread_id`s.
2. **What Can Go Wrong:**
   - **Disabling `virtual_mode=True` on `FilesystemBackend`:** Allows paths outside `root_dir` or host absolute paths (`C:\...` / `/etc/passwd`) to be accessed directly if unguarded. Keep `virtual_mode=True` for sandboxed path resolution.
   - **Passing `StoreBackend` without `store=` on `create_deep_agent(...)`:** `StoreBackend` reads from the agent's configured `BaseStore` at runtime; omitting `store=InMemoryStore()` raises an error on `/memories/` access.
   - **Trailing-slash mismatch in `CompositeBackend(routes=...)`:** Route keys should end with `/` (e.g., `"/repo/"`, `"/memories/"`) so prefix routing matches cleanly.
3. **Success Criteria:**
   - Agent searches `/repo/` with `grep` / `read_file`, gets blocked when trying to write `/repo/auth.py`, writes `/scratch/draft_patch.md` and `/memories/conventions.md` in Thread 1.
   - Thread 2 (`thread_id="refactor-t2"`) successfully reads `/memories/conventions.md` while confirming `/scratch/draft_patch.md` does not exist.

## What We Learned (Observed From Live Run)

- **`FilesystemPermission` blocks disk writes cleanly:** Trying `write_file` on `/repo/auth.py` returned `Error: permission denied for write on /repo/auth.py` while leaving `workspace_repo/auth.py` intact on disk (`'DEBUG login' in disk_auth == True`).
- **`StateBackend` vs `StoreBackend` isolation:** In Thread 2 (`refactor-t2`), `/memories/conventions.md` survived across threads via `StoreBackend` + `InMemoryStore`, while `/scratch/draft_patch.md` vanished because `StateBackend` is scoped to Thread 1.
- Read-only `/src/`, writable `/patches/`, persistent `/memories/` challenge saved in [CHALLENGE.md](CHALLENGE.md).
