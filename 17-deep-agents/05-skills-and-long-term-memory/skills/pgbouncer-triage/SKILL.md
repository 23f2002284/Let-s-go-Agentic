---
name: pgbouncer-triage
description: Triage PgBouncer connection pool exhaustion and ERR_PG_POOL_904 latency spikes.
---

# PgBouncer Pool Triage Playbook

## Diagnostic Checklist
1. Run `SHOW POOLS;` on the pgbouncer admin port (`6432`) and compare `cl_active` vs `cl_waiting`.
2. Inspect long-running idle-in-transaction sessions in `pg_stat_activity`.
3. Never bump `max_client_conn` without checking `default_pool_size` against Postgres `max_connections`.
