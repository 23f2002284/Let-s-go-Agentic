# Module 24-01: `ColBERT` Late Interaction (`MaxSim`) & `RAPTOR` Hierarchical RAG

**Stanford CS329Z Alignment:** Lecture 03 (*Retrieval-Augmented Generation: ColBERT & Hierarchical Indexing*)  
**Concept Card:** [T-31 — Contextual Integrity, MAST, ColBERT & Proactive GUM](../../teaching/concept-cards/T-31-contextual-integrity-mast-colbert-and-gum.md)  
**Challenge:** [CHALLENGE.md](./CHALLENGE.md) *(unsolved)*

---

## Plain-English Intuition

1. **`ColBERT MaxSim` (Stop Squashing an Entire Page Into One Number):**  
   Standard dense embeddings (`DPR`) average every word on a page into a single vector. If a 200-word runbook contains 150 words about routine routing and 1 critical line about *"rotate OAuth PKCE on OOM"*, averaging blurs the match. **`ColBERT`** stores **one small vector per token** ahead of time, then scores each query word against its *best* matching word in the doc (`sum_i max_j cos(q_i, d_j)`).
2. **`RAPTOR` (Search Both Paragraphs AND Chapter Summaries at Once):**  
   Flat RAG can only retrieve tiny leaf chunks (`top_k = 2`), so asking *"Summarize all 3 rollout phases"* misses pieces scattered across distant chunks. **`RAPTOR`** clusters chunks bottom-up (`Level 0` leaves → `Level 1` cluster summaries → `Level 2` root) and searches the **collapsed tree** across all levels together—picking summaries for big-picture questions and `Level 0` leaves for exact flags.

---

## How to Run & Verify

```powershell
# Run live demo (uses Gemini 2.5 Flash for RAPTOR summarization when GEMINI_API_KEY is set)
python "24-cs329z-additions/01-colbert-and-raptor-rag/main.py"

# Run deterministic unit tests (offline, zero API cost)
pytest "24-cs329z-additions/01-colbert-and-raptor-rag/test_lesson.py" -v
```

---

## Key References (Extracted in `resources/stanford-cs329z/`)

- Khattab & Zaharia (2020), *ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT* (`arXiv:2004.12832`)
- Stanford CS329Z Lecture 03 Slides & Transcript (`slides/lecture03.pdf`, `transcripts/L03.md`)
