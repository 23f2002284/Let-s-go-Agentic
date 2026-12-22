# Audit Notes 01 — Root Causes & How to Spot Them

1. **Missing reducer on `audit_log`**
   - *Bug:* `audit_log: list[dict[str, Any]]` defaults to `LastValue`, so `step_two` overwrites `step_one`'s entry silently.
   - *Fix:* `Annotated[list[dict[str, Any]], operator.add]`.

2. **In-place mutating, non-deduping, `None`-unsafe `merge_flags`**
   - *Bug:* `left.extend(right); return left` mutates caller/checkpoint objects in memory, crashes when `left is None`, and leaves duplicate `"HIGH_VALUE"` entries.
   - *Fix:* `return sorted(set(left or []) | set(right or []))`.

3. **Wrong aggregation operator (`operator.add`) on `risk_score`**
   - *Bug:* Summing normalized `[0, 1]` risk scores produces `1.25`, breaking threshold logic and semantic invariants!
   - *Fix:* Use a bounded monotonic reducer (`max_risk`) clamped to `[0.0, 1.0]`.
   - *Lesson:* Even when a reducer *exists*, always verify its mathematical semantics match the domain!
