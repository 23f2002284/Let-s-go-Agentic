# Challenge 24-01 · Hybrid `ColBERT MaxSim + RAPTOR` Cloud Incident Runbook Assistant

> **Domain:** Cloud Infrastructure & Architecture Q&A · **Builds on:** [main.py](main.py)

## Why This Matters

Enterprise architecture handbooks contain both **pinpoint configuration flags buried inside long operational runbooks** (which naive single-vector bi-encoders dilute) and **cross-section strategy questions** (which flat `top_k=3` leaf chunk retrieval misses because evidence sits in 8 separate subsections).

## Your Real-World Mission

Create `challenge_solution.py` (leave `main.py` untouched) using the primitives from `main.py`:

1. **Build a 9-Chunk Multi-Service Incident Handbook:**
   - Include at least 3 distinct service clusters (e.g., Auth/Gateway, Database/Failover, Observability/SLO) where one chunk hides an exact CLI/flag rule inside noisy background text.
2. **Implement Query-Routed `RAPTOR` + `ColBERT MaxSim` Retrieval:**
   - Build a 3-level `RAPTOR` tree (`Level 0 -> Level 1 -> Level 2`) using `build_raptor_tree(..., group_size=3)` and Gemini (`gemini-2.5-flash`) summarization.
   - Index all tree nodes with `colbert_maxsim_score` and compare `bi_encoder_score` vs `colbert_maxsim_score` on at least 2 multi-aspect needle queries and 2 cross-cluster synthesis queries.
3. **Verify Citation Grounding:**
   - Have your final QA synthesizer cite exact `node_id`s and report whether each answer came from a `Level 0` leaf or a `Level 1/2` `RAPTOR` summary.
   - Write 3 `pytest` tests proving: (a) `ColBERT MaxSim` beats `bi_encoder_score` on the noisy needle query, (b) `RAPTOR` collapsed search hits `Level >= 1` for an overview query, and (c) leaf flags remain intact at `Level 0`.
