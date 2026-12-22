# Module 24-05: Agent Privacy, Contextual Integrity (`PrivacyLens`) & Deanonymization

**Stanford CS329Z Alignment:** Lecture 17 (*Agent Safety & Guardrails*)  
**Concept Card:** [T-31 — Contextual Integrity, MAST, ColBERT & Proactive GUM](../../teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

1. **Regex PII Stripping Is Blind to Context:** Masking SSNs and phone numbers won't stop an agent from reading Maya's doctor's note in email and announcing *"Maya has an oncology appointment"* in `#general-chat`. **`PrivacyLens` / Nissenbaum's 5-Tuple Contextual Integrity** evaluates every outbound transfer across `(Subject, Sender, Recipient, Attribute, Transmission Principle)`.
2. **Agentic Deanonymization:** Even if every field is anonymized (`"Zurich engineer"` + `"2019 grad"` + `"Rust tax module"`), joining quasi-identifiers across 3 tool outputs can narrow a cohort down to **1 specific person (`k = 1`)**.

---

## How to Run & Verify

```powershell
# Run live PrivacyLens simulation (uses Gemini 2.5 Flash when GEMINI_API_KEY is set)
python "24-cs329z-additions/05-contextual-integrity-and-privacy/main.py"

# Run deterministic unit tests (offline)
pytest "24-cs329z-additions/05-contextual-integrity-and-privacy/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Shao et al. (NeurIPS D&B 2024), *PrivacyLens: Evaluating Privacy Norm Awareness of LMs in Action* (`arXiv:2409.00138`)
- Zhang & Yang (2025), *Searching for Privacy Risks in LLM Agents via Simulation* (`arXiv:2508.10880`)
- Li (2026), *Agentic LLMs as Powerful Deanonymizers* (`arXiv:2601.05918`)
- Wen et al. (2026), *Contextualized Privacy Defense for LLM Agents* (`arXiv:2603.02983`)
