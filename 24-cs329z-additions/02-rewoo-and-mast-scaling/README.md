# Module 24-02: `ReWOO` Planning, `MAST` Failure Taxonomy & Multi-Agent Scaling

**Stanford CS329Z Alignment:** Lectures 06 (*Agent Design Patterns*) & 08 (*Multi-Agent Systems*)  
**Concept Card:** [T-31 — Contextual Integrity, MAST, ColBERT & Proactive GUM](../../teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

1. **`ReWOO` (*Reasoning WithOut Observation*):** Instead of making an LLM wait on every single tool response (`ReAct`: LLM → Tool 1 → LLM → Tool 2 → LLM), **`ReWOO`** drafts the whole execution DAG upfront with variable placeholders (`#E1 = lookup_owner(svc)`, `#E2 = lookup_slack(#E1)`), runs all tools cleanly in Python, and calls the LLM once at the end (`2` total LLM calls!).
2. **`MAST` 14-Mode Failure Taxonomy (*Why Do Multi-Agent Systems Fail?*):** Multi-agent systems rarely crash from Python exceptions—they fail quietly from **System Design/Role Drift (`FM-1`)**, **Ignoring Peer Blockers / Goal Conflicts (`FM-2`)**, or **Accepting Unverified Claims (`FM-3`)**.
3. **Science of Scaling Agent Systems:** Adding agents isn't free. On tightly coupled sequential tasks, message-passing overhead and coordination failures often make a **single focused agent** cheaper, faster, and *more accurate* than a 4-agent team.

---

## How to Run & Verify

```powershell
# Run live demo (Gemini structured ReWOO planner + solver when GEMINI_API_KEY is set)
python "24-cs329z-additions/02-rewoo-and-mast-scaling/main.py"

# Run deterministic unit tests (offline)
pytest "24-cs329z-additions/02-rewoo-and-mast-scaling/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Xu et al. (2023), *ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models* (`arXiv:2305.18323`)
- Cemri et al. (2025), *Why Do Multi-Agent LLM Systems Fail?* (`arXiv:2503.13657`)
- Kim et al. (2025), *Towards a Science of Scaling Agent Systems* (`arXiv:2512.08296`)
