# Audit Notes 05 — Root Causes & How to Spot Them

1. **Patching head (`thread_id`-only config) instead of historical `target.config`**
   - *Bug:* `app.update_state(cfg, ...)` lacks `checkpoint_id`, so it edits the *end* of the run rather than rewinding before `decide`.
   - *Fix:* Find the snapshot where `"decide" in snap.next` and pass `snap.config`.

2. **Wrong `as_node` (`"decide"` instead of `"upstream"`)**
   - *Bug:* Telling LangGraph the edit came from `"decide"` skips `decide` (or lands on the wrong edge).
   - *Fix:* Pass `as_node="upstream"` so Pregel schedules `decide` next with `val=10`.

3. **Passing `{"val": new_val}` instead of `None` to `app.invoke`**
   - *Bug:* Any non-`None` dict passed to `invoke()` starts a brand-new run from `START` — re-executing `upstream` (which overwrites `val` back to `999`!).
   - *Fix:* Resume forks strictly with `app.invoke(None, config=forked_cfg)`.
