# Challenge 17-05 · Build 2 `SKILL.md` Packs & Verify Cross-Session Style Memory

> **Domain:** SQL Optimization & Ops Assistant · **Builds on:** [main.py](main.py)

## Why This Matters

Team coding/ops assistants shouldn't just passively follow static prompts—they should support **layered skill packs** (user skills overriding base skills, or explicit `pinned_skills`) AND **accumulate learned preferences** in `/memories/AGENTS.md` across separate sessions without duplicating rules.

## Your Mission

1. **Create 2 New `SKILL.md` Packs (With Layered Override):**
   - `/skills/base/query-review/SKILL.md` (`name: query-review`, generic SQL checklist)
   - `/skills/team/query-review/SKILL.md` (`name: query-review`, overrides `base` because later sources win in `SkillsMiddleware`!)
   - `/skills/team/incident-postmortem/SKILL.md` (`name: incident-postmortem`, RCA template)
2. **Verify Override + `pinned_skills` Deterministically:**
   - Run a query invoking `pinned_skills=["incident-postmortem"]` and verify the response follows your `incident-postmortem` template.
   - Run a SQL review query and assert the agent reads `/skills/team/query-review/SKILL.md` (NOT `base`), proving last-source-wins override.
3. **Cross-Session Style Evolution Test:**
   - In Thread A, teach a formatting rule (e.g., `"Always wrap SQL blocks in -- BEGIN MIGRATION / -- END MIGRATION"`).
   - In Thread B, update `/memories/AGENTS.md` cleanly using `edit_file` (without wiping earlier rules), then verify Thread C obeys **both** rules!
