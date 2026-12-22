# Audit Notes 06 — Root Causes & How to Spot Them

1. **Independent `MemorySaver()` inside subgraph**
   - *Bug:* `sub.compile(checkpointer=MemorySaver())` isolates subgraph checkpoints from the parent `SqliteSaver`, breaking crash-safe nested interrupts and unified `get_state(..., subgraphs=True)` inspection.
   - *Fix:* Compile subgraphs with `checkpointer=None` so they inherit the parent checkpointer automatically.

2. **Missing `graph=Command.PARENT`**
   - *Bug:* `Command(goto="escalate")` looks inside the **subgraph** for `"escalate"`, which only exists on the parent!
   - *Fix:* Pass `graph=Command.PARENT`.

3. **`operator.add` double-appending across shared schema boundary**
   - *Bug:* Passing parent `audit_log` into the subgraph and returning it whole causes parent `operator.add` to concatenate `[parent.start] + [parent.start, sub.ok]`.
   - *Fix:* Give the subgraph dedicated `SubInput` (omitting `audit_log`) and `SubOutput` (containing only new subgraph entries).
