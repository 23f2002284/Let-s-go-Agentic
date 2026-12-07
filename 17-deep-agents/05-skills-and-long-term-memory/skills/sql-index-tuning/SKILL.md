---
name: sql-index-tuning
description: Diagnose slow PostgreSQL sequential scans and design composite B-tree or partial indexes safely.
---

# SQL Index Tuning Playbook

## Diagnostic Checklist
1. Check `WHERE` equality columns first, then range/sort columns (`ORDER BY`, `>`, `<`) following the **Equality -> Sort -> Range** column order rule.
2. Prefer **partial indexes** (`WHERE status = 'pending'`) when queries target a small active slice (<10% of table rows).
3. Avoid redundant single-column indexes if a composite index already has that column as its leading prefix.
4. Always verify selectivity before indexing low-cardinality booleans.
