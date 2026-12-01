# Phase 5.5.3 · Safe File System Tools (`03-file-system-tools`)

Four workspace-scoped file tools (`list_workspace_files`, `read_workspace_file`, `write_workspace_note`, `search_workspace_text`) protected by `Path.resolve().is_relative_to(SANDBOX_ROOT)`, an extension allowlist (`.txt`, `.md`, `.json`), and byte-size caps.

## How to Run

```bash
python 09-real-tools/03-file-system-tools/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Allow an agent to list, read, search, and write notes strictly inside `workspace/`, while rejecting path escapes (`../../.env`), disallowed extensions (`.py`), and oversized files.
2. **What Can Go Wrong:**
   - **Path traversal (`../` or absolute paths):** Naive `os.path.join` lets an agent read `.env` or overwrite `main.py`.
   - **Executable file drops:** Allowing `.py` or `.sh` writes lets an agent alter executable code.
   - **Context flooding:** Reading a 50MB log file crashes the context window without `MAX_FILE_BYTES`.
3. **Success Criteria:**
   - `../../.env`, `evil.py`, and absolute paths raise `ValueError` loudly.
   - Agent reads the seeded files and writes `workspace/summary.md` cleanly.

## What We Learned (Observed From Live Run)

- `Path.resolve().is_relative_to(SANDBOX_ROOT)` blocked both relative escapes (`../../.env`) and absolute OS paths (`C:/Windows/System32/drivers/etc/hosts`), while the extension allowlist blocked `evil.py`.
- Gemini cleanly sequenced `list_workspace_files -> read_workspace_file x2 -> write_workspace_note('summary.md')` and verified the written 3-bullet summary on disk.
- Symlink & backup challenge saved in [CHALLENGE.md](CHALLENGE.md).

