# Lesson 17-05 · Skills (`SKILL.md` Progressive Disclosure) & Long-Term Memory (`/memories/`)

> **Domain:** SQL Optimization & Ops Assistant · **Concepts:** `SkillsMiddleware`, `SKILL.md` YAML Frontmatter, Progressive Disclosure, `MemoryMiddleware` (`AGENTS.md`), `StoreBackend` Cross-Session Learning

Demonstrates DeepAgents' **progressive-disclosure skills** (`skills=["/skills/"]`) paired with **cross-session long-term memory** (`memory=["/memories/AGENTS.md"]` backed by `StoreBackend`):
- At startup, `SkillsMiddleware` loads *only* each skill's YAML `name` and `description` (~50 tokens/skill) into the system prompt, keeping 50+ skills cheap.
- When a task matches `sql-index-tuning`, the agent reads `/skills/sql-index-tuning/SKILL.md` on demand via `read_file` without loading unrelated skills (`pgbouncer-triage`).
- Meanwhile, `MemoryMiddleware` loads `/memories/AGENTS.md` from `StoreBackend` (`InMemoryStore`) at the start of every fresh thread so team conventions learned in Session 1 automatically govern Session 2.

## Files

- `skills/sql-index-tuning/SKILL.md` — Index column ordering & partial-index playbook.
- `skills/pgbouncer-triage/SKILL.md` — Distractor skill for PgBouncer pool triage (should stay unloaded on SQL indexing tasks).
- `main.py` — Mounts `/skills/` (`FilesystemBackend`) and `/memories/` (`StoreBackend`) behind `CompositeBackend`, writes team DDL rules to `/memories/AGENTS.md` in Session 1, and verifies Session 2 (`thread_id="sql-ops-t2"`) loads `sql-index-tuning/SKILL.md` on demand and obeys the saved memory rules.
- `CHALLENGE.md` — Unsolved follow-up challenge building 2 custom `SKILL.md` packs with pinned skills & cross-session style verification.

## How to Run

```bash
python 17-deep-agents/05-skills-and-long-term-memory/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Expose two `SKILL.md` packs via progressive disclosure (`skills=["/skills/"]`), persist a team DDL convention into `/memories/AGENTS.md` during Session 1, and prove Session 2 applies both the loaded `sql-index-tuning` skill and the persisted memory in a brand-new `thread_id`.
2. **What Can Go Wrong:**
   - **Stuffing full playbooks in `system_prompt` instead of `SKILL.md`:** Kills prompt budget as skills scale to dozens of SOPs. Keep frontmatter `description` crisp (<1024 chars) and let `read_file` pull the body only when relevant.
   - **Putting `/memories/AGENTS.md` only in `StateBackend`:** Ephemeral `StateBackend` vanishes on a new `thread_id`; `memory=[...]` requires `StoreBackend` + `store=InMemoryStore()` (or persistent DB store) to survive across threads.
   - **Missing `FilesystemPermission` on `/skills/`:** Make `/skills/` read-only so an agent never accidentally edits shared team skills during a normal user query.
3. **Success Criteria:**
   - Session 1 saves the `CONCURRENTLY` + `DROP INDEX` rollback policy to `/memories/AGENTS.md`.
   - Session 2 (`sql-ops-t2`) reads `/skills/sql-index-tuning/SKILL.md` (and does *not* read `pgbouncer-triage/SKILL.md`) and outputs an index migration containing both `CREATE INDEX CONCURRENTLY` and `DROP INDEX CONCURRENTLY` without being reminded in the prompt.

## What We Learned (Observed From Live Run)

- **True progressive disclosure in action:** In Session 2 (`sql-ops-t2`), Gemini saw both skill names/descriptions in the prompt, called `read_file` ONLY on `/skills/sql-index-tuning/SKILL.md`, and left `/skills/pgbouncer-triage/SKILL.md` completely unloaded.
- **Zero-tool startup memory recall:** `MemoryMiddleware` automatically injected `/memories/AGENTS.md` (written in Session 1 via `StoreBackend`) into Session 2's system prompt, producing `CREATE INDEX CONCURRENTLY` + `DROP INDEX CONCURRENTLY` rollback + partial index `(tenant_id, created_at DESC) WHERE status = 'pending'` without any reminder.
- Layered source-override & `pinned_skills` challenge saved in [CHALLENGE.md](CHALLENGE.md).
