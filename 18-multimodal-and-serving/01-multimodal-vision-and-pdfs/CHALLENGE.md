# Challenge 18-01 · Detect Visual Spec Mismatches From Screenshot + JSON Spec

> **Domain:** UI & FinOps Document QA · **Builds on:** [main.py](main.py)

## Why This Matters

UI regressions often pass DOM unit tests while looking broken visually: a `"Pay Now"` button overlaps a banner, a badge renders red instead of green, or a total displays `$0.00` instead of `$2,200.00`. Comparing a **rendered screenshot** against a **ground-truth JSON UI spec** catches visual bugs automatically!

## Your Mission

1. **Generate a Mock UI Checkout Card (`ui_checkout_buggy.png`) + `ui_spec.json`:**
   - Define `ui_spec.json` expecting:
     - `header_text`: `"Confirm Order #409"`
     - `primary_cta_label`: `"Pay $2,200.00"`
     - `primary_cta_color`: `"green"`
     - `warning_banner_present`: `false`
   - Render `ui_checkout_buggy.png` with **2 deliberate visual mismatches** (e.g., button colored **red** reading `"Pay $0.00"` and an error banner `"Gateway Offline"` visible).
2. **Multimodal Visual Diff Agent (`VisualAuditReport`):**
   - Pass both `ui_checkout_buggy.png` (`{"type": "image", ...}`) and `ui_spec.json` text to Gemini `with_structured_output(VisualAuditReport)` (`passed: bool`, `mismatches: list[VisualMismatch]`).
3. **Assertions:**
   - Assert `report.passed is False` and `len(report.mismatches) >= 2`, catching both the wrong CTA text/color and the unexpected warning banner!
