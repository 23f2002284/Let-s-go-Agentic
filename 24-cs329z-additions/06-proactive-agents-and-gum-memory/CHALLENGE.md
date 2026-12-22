# Challenge 24-06 · Mixed-Initiative Developer Copilot (`GUM` + `MemGPT` + Memory Stream)

> **Domain:** Proactive Personal & Developer Productivity · **Builds on:** [main.py](main.py)

## Why This Matters

An always-on coding copilot that pops up notifications on every file save becomes unbearable (`C_interrupt` >> benefit), while one that drops old deployment pins (`MemGPT` overflow) or shares someone else's Slack message visible on screen violates user trust.

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched) using the building blocks from `main.py`:

1. **Build an Observation-to-GUM Pipeline Over 8 Workspace Events:**
   - Feed terminal errors, browser docs reads, calendar deadlines, and an incidental Slack message preview into `MemoryStream`, triggering `maybe_reflect(...)` via Gemini (`gemini-2.5-flash`) once importance exceeds `25`.
2. **Enforce `MemGPTContextPager` Memory Paging (`max_working_items=3`):**
   - Demonstrate evicting a `"Prod AWS Account Lock Pin"` to archival storage under overflow and paging it back cleanly when a subsequent query asks about prod deploy rules.
3. **Wire a Mixed-Initiative Interruption Policy + `pytest`:**
   - Route 4 candidate hypotheses through `decide_proactive_intervention(...)`, logging `"PROACTIVE_SUGGEST"`, `"BACKGROUND_PREP"`, and `"SILENT_NOOP"` cleanly, with 3 `pytest` tests verifying reflection synthesis, archival page-in recovery, and bystander blocking.
