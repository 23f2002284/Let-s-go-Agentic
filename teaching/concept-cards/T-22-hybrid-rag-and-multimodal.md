# Concept Card: T-22 · Hybrid RAG (`BM25` + `RRF`) & Multimodal Loops

## 🧠 The One-Line Idea
Production agents don't rely on plain dense vectors or plain text alone: **Hybrid RAG** fuses exact lexical matching (`BM25`) with semantic search (`Dense`) via **Reciprocal Rank Fusion** + **Parent-Child expansion**, while **Multimodal Loops** pair compact structured metadata (PDF/DOM) with live **Vision screenshots** to act and verify.

## 🌍 Real-World Analogy
- **Hybrid BM25 + RRF + Parent-Child:** Searching a technical manual using **both** the exact error-code index at the back (`BM25` for `ERR_PG_POOL_904`) **and** the conceptual table of contents (`Dense` for `"memory spikes"`), ranking results by combined rank (`1/(k+rank)`), then reading the entire surrounding runbook (`Parent`) rather than a 2-sentence snippet.
- **Multimodal & Browser QA Loop:** A **pilot flying with both cockpit instruments and windows**—DOM CSS selectors tell the agent exact switches (`#service-select`), while Vision screenshots verify what actually rendered on screen (green banner vs red error).

## 🤔 Why Does This Matter in AI Agents?
1. **Exact codes break pure dense embeddings:** Vector search frequently misses literal error codes (`ERR_PG_POOL_904`, `TLS_HANDSHAKE_525`), while BM25 catches them immediately; RRF merges both without score calibration.
2. **Documents aren't always plain text:** Charts, invoices (`application/pdf`), and live web apps render critical state visually—requiring LangChain v1 `base64` multimodal blocks + deterministic post-checks (`sum(lines) == total`).
3. **Verify visual outcomes:** In browser automation, clicking a button doesn't prove success—observing the post-action screenshot (`verify`) closes the loop.

## 👀 What It Looks Like in Code (10 lines max)
```python
# 1. Hybrid RRF score across retrievers:
rrf_score = (1 / (60 + bm25_rank) if bm25_rank else 0) + (1 / (60 + dense_rank) if dense_rank else 0)

# 2. Multimodal Vision + PDF block in LangChain v1:
msg = HumanMessage(content=[
    {"type": "text", "text": "Extract invoice & verify banner:"},
    {"type": "image", "base64": png_b64, "mime_type": "image/png"},
    {"type": "file", "base64": pdf_b64, "mime_type": "application/pdf"},
])
```

## ❓ The Question to Ask Yourself After
*Why does Reciprocal Rank Fusion (`1 / (k + rank)`) avoid brittle score-scaling bugs between BM25 and vector distance, and why should a Playwright browser agent combine compact DOM selectors with Vision screenshots instead of relying on either alone?*

## 🔗 Next Concept to Read
Review the full Playbook in [agent-analogies-master.md](../analogies/agent-analogies-master.md) or test yourself with [all-self-checks.md](../study-questions/all-self-checks.md)!
