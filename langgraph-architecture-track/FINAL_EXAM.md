# Final Exam: Design From Scratch & Audit Without Hints

Once you have completed `v0` → `v7`, test yourself on an **unseen problem** with **zero starter code** and **zero hints**.

---

## Part A — Blank-Sheet Architecture Design (~30–45 min)

Design (on paper or markdown — **before** writing any Python) the complete LangGraph architecture for:

### Domain: **Enterprise Vendor Security Onboarding & Exception Desk**
Companies submit new SaaS vendors (name, domain, data classification `PUBLIC | INTERNAL | PII | PCI`, SOC2 report text, annual spend, sponsor email). Your workflow must:

1. Extract structured vendor metadata from a messy free-text intake packet via an LLM, exposing only a safe public status receipt to the requester (hiding raw SOC2 text and internal risk notes).
2. Track every screening finding, deduplicated risk flag, and highest observed severity across the entire onboarding lifecycle without ever losing or lowering a prior risk finding.
3. Route low-risk `PUBLIC` vendors (< $5,000) to auto-approval; route clearly banned jurisdictions to immediate rejection; send `INTERNAL`/`PII`/`PCI` vendors into a **security-review memo writer ↔ policy-critic loop** bounded by a hard revision cap and step budget.
4. Run a **variable number** of parallel automated checks (`domain_age`, `breach_feed`, plus `soc2_control_check` for `INTERNAL+`, `dpa_check` for `PII+`, `pci_dss_check` for `PCI`) — handling the case where `0` automated checks are configured — and combine all results once.
5. Pause durably across server restarts for:
   - Single Security Lead approval (`$5k–$50k` or `INTERNAL`).
   - Sequential Security Lead **then** Legal Counsel approval (`> $50k` or `PII`/`PCI`).
   - Guarantee that sending the onboarding email or recording provisioning tickets **never** fires twice when resumed.
6. Allow incident responders to rewind a completed vendor onboarding to *before* final approval, override a mistaken breach score without re-running extraction or parallel checks, and preserve the original erroneous timeline untouched.
7. Encapsulate provisioning (create SSO app → register billing vendor → post Slack announcement) in a separate unit where failure on step 2 automatically reverses step 1 in LIFO order and escalates to manual IT ops.
8. Run safely for multiple customer tenants: remember previously rejected vendors across future submissions *per tenant* (zero cross-tenant leakage), cache unchanging compliance checklists for 5 minutes, retry flaky breach-feed APIs safely, and **never** put live API clients or secrets into checkpoints.

**Deliverable:** Write your own `DESIGN.md` covering all 8 items from [REVIEW_CHECKLIST.md](./REVIEW_CHECKLIST.md) (data buckets, exact `TypedDict`s + reducers, Mermaid graph, failure/replay invariants, and 8 key tests), then grade yourself against [exam/RUBRIC.md](./exam/RUBRIC.md).

---

## Part B — Capstone Multi-Bug PR Audit (No Hints!)

An AI coding assistant submitted [exam/buggy_capstone.py](./exam/buggy_capstone.py) implementing a mini Vendor Security Onboarding graph. It compiles and looks clean — **but contains 6 subtle production bugs spanning `v0`–`v7`**.

1. Read [exam/buggy_capstone.py](./exam/buggy_capstone.py) carefully **first** and write down every bug you find, which version concept it violates, and how it fails in production.
2. Run the failing test suite:
   ```powershell
   pytest "langgraph-architecture-track/exam/test_capstone.py" -v --tb=short
   ```
3. Fix `exam/buggy_capstone.py` until all tests pass.
4. Score yourself using [exam/RUBRIC.md](./exam/RUBRIC.md).
