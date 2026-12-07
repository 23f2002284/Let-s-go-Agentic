# Missing Important Concepts & Readiness Check

You have now built, run, and documented **all core modules across Phases 1–6** (`01-fundamentals` through `14-cost`), all **14 Concept Cards** (`T-01`..`T-14`), the **Analogies Playbook**, and **20+ hands-on challenges**.

## 🚦 Readiness Verdict: **STOP Learning Isolated Toy Concepts — Move to Your Resources & Phase 7!**

You already know more than enough architecture, RAG, evaluation, async, observability, security, memory, protocols, and cost patterns to read the primary references and build real multi-feature projects. Learning the remaining edge concepts *on paper* before building Phase 7 projects yields diminishing returns — learn them **just-in-time** when a real project needs them!

---

## 5 Important Concepts Not Yet Built (For Just-in-Time Mastery)

1. **Context Engineering & Tool-Output Compaction**
   - *Why it matters:* Real APIs return 30KB payloads. Instead of stuffing raw JSON into message history, compact tool responses (keep IDs + summaries, offload full blobs to artifact files) and keep `SystemMessage + tool schemas` stable at the front for **prefix/KV caching**.
2. **Idempotency Keys & Compensating Actions (Saga Pattern)**
   - *Why it matters:* If an agent retries a `send_invoice` or `create_ticket` tool after a timeout, it can double-charge or double-send unless side-effecting tools accept deterministic `idempotency_key` arguments.
3. **Durable Persistent Checkpointers (`SqliteSaver` / `PostgresSaver`) + `interrupt()`**
   - *Why it matters:* `MemorySaver` vanishes if the Python process restarts. Production HITL agents waiting hours/days for human approval need database-backed checkpoints and LangGraph's `interrupt()` primitive.
4. **Hybrid Search (BM25 + Dense Vectors + Reciprocal Rank Fusion)**
   - *Why it matters:* Pure vector embeddings struggle on exact error codes (`PULSE_429`, `ERR_CONNECTION_RESET`). Combining lexical BM25 + dense vectors before cross-encoder reranking fixes exact-match blind spots (saved in [Challenge 5.3](../../05-rag/03-rag-with-reranking/CHALLENGE.md)).
5. **Multimodal & Browser / Computer-Use Loops**
   - *Why it matters:* Modern agents inspect screenshots, PDFs with charts, and live DOMs (e.g., Playwright action → screenshot observation → verify state).

---

## Recommended Next Sequence

1. **Read 2 foundational resources first** from [TODOS.md](../../TODOS.md):
   - *Anthropic: Building Effective Agents*
   - *LangGraph Conceptual Guide*
2. **Do a fun "Boss Pass" on 3–5 saved `CHALLENGE.md` files** (especially [05-rag/01-basic-rag/CHALLENGE.md](../../05-rag/01-basic-rag/CHALLENGE.md), [06-evaluation/03-trajectory-eval/CHALLENGE.md](../../06-evaluation/03-trajectory-eval/CHALLENGE.md), [10-security/01-prompt-injection/CHALLENGE.md](../../10-security/01-prompt-injection/CHALLENGE.md)).
3. **Quiz your friend (or yourself)** with [teaching/study-questions/all-self-checks.md](../study-questions/all-self-checks.md) + [teaching/analogies/agent-analogies-master.md](../analogies/agent-analogies-master.md).
4. **Build Phase 7 (`19-challenges/` & `20-mini-projects/`)** following [CURRICULUM_ROADMAP.md](../CURRICULUM_ROADMAP.md)!
