# Module 24-06: Proactive Agents, `Generative Agents` Memory Stream, `MemGPT` & `GUM`

**Stanford CS329Z Alignment:** Lectures 07 (*Memory Architectures*), 18 (*ACI*), & 19 (*Proactive Agents & General User Models*)  
**Concept Card:** [T-31 — Contextual Integrity, MAST, ColBERT & Proactive GUM](../../teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

1. **`Generative Agents` Memory Stream (`Recency × Importance × Relevance`):** Instead of naive FIFO chat history, score every observation by how *fresh*, how *consequential*, and how *relevant* it is—and periodically synthesize higher-level **reflections**.
2. **`MemGPT` OS-Tiered Paging:** Working prompt memory is small like RAM. Page old facts out to external **Archival Storage**, and explicitly page matching memories back into RAM when needed.
3. **Proactive Agents & `GUM` (*General User Models*):** Rather than waiting passively to be prompted, an Observer infers confidence-calibrated user intentions from workspace streams and uses **Horvitz Expected Utility** ($p \cdot U_{\text{act}} - (1-p) \cdot C_{\text{interrupt}}$) plus **bystander privacy checks** to pick `PROACTIVE_SUGGEST`, `BACKGROUND_PREP`, or `SILENT_NOOP`.

---

## How to Run & Verify

```powershell
# Run live demo (uses Gemini 2.5 Flash for memory stream reflection when GEMINI_API_KEY is set)
python "24-cs329z-additions/06-proactive-agents-and-gum-memory/main.py"

# Run deterministic unit tests (offline)
pytest "24-cs329z-additions/06-proactive-agents-and-gum-memory/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Park et al. (UIST 2023), *Generative Agents: Interactive Simulacra of Human Behavior* (`arXiv:2304.03442`)
- Packer et al. (2023), *MemGPT: Towards LLMs as Operating Systems* (`arXiv:2310.08560`)
- Shaikh et al. (UIST 2025), *Creating General User Models from Computer Use* (`arXiv:2505.10831`)
- Shaikh et al. (2026), *Learning Next Action Predictors from Human-Computer Interaction* (`arXiv:2603.05923`)
