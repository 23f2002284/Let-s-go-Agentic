# Lesson 18-01 · Multimodal Vision & PDF Structured Extraction

> **Domain:** UI & FinOps Document QA · **Concepts:** LangChain v1 Multimodal Content Blocks (`type: "image"`, `type: "file"`), Gemini Vision & Native PDF Parsing, `with_structured_output(...)` + Deterministic Math Verification

Demonstrates passing **images (`.png`)** and **PDF documents (`.pdf`)** directly to `ChatGoogleGenerativeAI` using LangChain v1's standard `base64` content blocks (`{"type": "image", ...}` and `{"type": "file", "mime_type": "application/pdf", ...}`) paired with Pydantic `with_structured_output(...)` and deterministic post-extraction invariant checks.

## Files

- `main.py` — Generates a crisp bar chart (`assets/cloud_spend_chart.png`) and PDF invoice (`assets/vendor_invoice.pdf`) via Pillow, extracts a typed `ChartSpendReport` from the chart image, extracts a typed `ExtractedInvoice` from the PDF, and validates line-item math in Python.
- `CHALLENGE.md` — Unsolved follow-up challenge for detecting visual UI mismatches between a rendered screenshot and a JSON spec.

## How to Run

```bash
python 18-multimodal-and-serving/01-multimodal-vision-and-pdfs/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Send base64-encoded PNG charts and PDF invoices via LangChain v1 multimodal blocks to Gemini, parse into typed Pydantic models, and verify deterministic numeric invariants (`sum(line_items) == total_due_usd`).
2. **What Can Go Wrong:**
   - **Tiny unreadable bitmap fonts:** Generating charts/PDFs with default 10px bitmap text causes OCR errors (`$19,500` read as `$18,500`); render at high DPI / larger font sizes (`size>=18`).
   - **Trusting extracted invoice totals blindly:** Vision models can misread a single digit on a blurry scan—always validate `sum(line_items) == total_due_usd` in Python before booking payments.
   - **Legacy vs v1 multimodal blocks:** `langchain-google-genai>=4` supports standard v1 blocks (`{"type": "image", "base64": ..., "mime_type": "image/png"}` and `{"type": "file", "base64": ..., "mime_type": "application/pdf"}`).
3. **Success Criteria:**
   - Chart extraction accurately recovers all 4 quarters (`Q1..Q4`), identifies `Q3` as `peak_quarter` (`$31,000`), and captures the spike alert.
   - PDF extraction accurately recovers `INV-2026-409`, `Northstar Cloud Ltd.`, all 3 line items, and passes the Python math invariant (`$2,200.00 == $2,200.00`).

## What We Learned (Observed From Live Run)

- **LangChain v1 standard multimodal blocks work cleanly across both PNG and PDF:** `{"type": "image", "base64": ..., "mime_type": "image/png"}` extracted `Q1..Q4` (`$12,000`..`$31,000`) + `"SPIKE ALERT"` from `cloud_spend_chart.png`, and `{"type": "file", "base64": ..., "mime_type": "application/pdf"}` extracted all 3 line items (`$1,400 + $650 + $150`) from `vendor_invoice.pdf`.
- **Deterministic post-extraction math check:** Comparing `sum(line_items)` against `total_due_usd` in Python (`Math Valid=True`) catches silent OCR digit errors before downstream FinOps actions run.
- Screenshot vs JSON UI spec mismatch challenge saved in [CHALLENGE.md](CHALLENGE.md).
