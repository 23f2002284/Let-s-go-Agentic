# Challenge 6.2: Refactor All 10 Quest Prompts to Versioned YAML

> Saved for later — complete after finishing the core modules!
> (Maps directly to Phase 6.1's Challenge in `MASTER_PLAN.md`!)

## Your Mission

1. Extract the system prompts from all 10 quests (`01-fundamentals` through `04-production-and-control`) into a shared `prompts/` registry using `.yaml` files with a `version: 1.0.0` field.
2. Reuse `load_prompt` and `render_prompt` from `11-prompting/02-prompt-templates/main.py` so every quest loads its latest prompt version cleanly at runtime!
