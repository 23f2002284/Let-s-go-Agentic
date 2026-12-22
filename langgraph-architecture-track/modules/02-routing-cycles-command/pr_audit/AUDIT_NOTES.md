# Audit Notes 02 — Root Causes & How to Spot Them

1. **Unbounded critic cycle (`critic`)**
   - *Bug:* Never checks `revision_count >= max_revisions`, so a stubborn LLM critic loops until `GraphRecursionError` crashes the run.
   - *Fix:* Always guard every cycle with an explicit state counter exiting to `finish` / graceful synthesis.

2. **Missing `Command[Literal["draft", "finish"]]` annotation**
   - *Bug:* Untyped `-> Command` hides outgoing branches from `draw_mermaid()` and graph inspection tools.
   - *Fix:* Annotate `-> Command[Literal["draft", "finish"]]` (or pass `destinations=("draft", "finish")` to `add_node`).

3. **Typo route name + impure side effect inside `policy_router`**
   - *Bug:* Returning `"fasttrack"` fails path-map lookup, and writing to `ROUTER_SIDE_EFFECTS` inside a router can run unexpectedly during graph retries/replays.
   - *Fix:* Keep routing functions pure and typed with `Literal[...]`.
