# Phase 6.2.3 · Episodic Memory (`03-episodic-memory`)

Captures structured post-run reflections (`EpisodeRecord`: domain, outcome, `lesson_learned`, `pitfall_to_avoid`) into `episodes.jsonl` and injects relevant past lessons into future runs so an agent learns from prior failures rather than repeating them.

## How to Run

```bash
python 12-memory/03-episodic-memory/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Distill completed runs into structured `EpisodeRecord` entries saved in `episodes.jsonl`, retrieve relevant past episodes on subsequent tasks, and guide the next run away from recorded pitfalls.
2. **What Can Go Wrong:**
   - **Storing raw multi-KB logs:** Dumping entire traces into episodic memory bloats prompts — store crisp distilled lessons + pitfalls.
   - **Missing failure tagging:** Saving only successes loses the highest-value signal (`outcome="failure"` + `pitfall_to_avoid`).
3. **Success Criteria:**
   - Run 1's HTTP 401 failure lesson is saved and recalled in Run 2, causing Run 2's generated snippet to use `X-Pulse-Key` instead of `Authorization: Bearer`.

## What We Learned (Observed From Live Run)

- Run 1 distilled a noisy HTTP 401 failure into a crisp `EpisodeRecord` (`outcome='failure'`, `pitfall_to_avoid="Sending the API key in 'Authorization: Bearer'"`).
- Run 2 recalled that episode before generating code and explicitly emitted `X-Pulse-Key` in both Python `httpx` and `curl` snippets.
- Combined memory architecture challenge saved in [CHALLENGE.md](CHALLENGE.md).

