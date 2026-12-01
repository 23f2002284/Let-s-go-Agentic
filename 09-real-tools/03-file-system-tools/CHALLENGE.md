# Challenge 5.16: Symlink Escape & Atomic Backup Guard

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Add a **pre-write backup** in `write_workspace_note`: whenever overwriting an existing file, save `<filename>.bak.txt` in a `.backups/` folder inside `SANDBOX_ROOT` before writing.
2. Add a check rejecting any path component that is a **symlink** pointing outside `SANDBOX_ROOT`, and write 4 `pytest` tests verifying backups and symlink blocking!
