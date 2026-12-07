# Challenge 04-02 · Time-Travel Debugger (`update_state` & Timeline Fork)

> **Domain:** Ops State / Debugging · **Builds on:** [main.py](main.py)

## Why This Matters

[main.py](main.py) fetches `get_state_history(config)` and stops at `len(state_history)` — it never actually *travels back in time* to fix a bad state and fork a clean timeline.

## Your Mission

1. Expand the graph to 2 nodes (`extract_order` → `confirm_order`) storing `order_total: float` and `status: str` in `AgentState`.
2. Run a turn where `extract_order` intentionally saves a corrupted value (`order_total = 99999.0`).
3. Use `app.get_state_history(config)` to find the checkpoint right before `confirm_order`, call `app.update_state(prior_checkpoint.config, {"order_total": 49.99})`, and resume from the forked `config` so `confirm_order` runs with the corrected `$49.99` total without re-running Turn 1!
