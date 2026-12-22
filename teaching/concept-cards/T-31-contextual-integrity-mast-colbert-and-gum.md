# Concept Card `T-31`: Contextual Integrity (`PrivacyLens`), `MAST` Failures, `ColBERT` & Proactive `GUM`

**Source Alignment:** Stanford CS329Z Lectures 03 (`ColBERT`, `RAPTOR`), 06 (`ReWOO`), 07 (`Generative Agents`, `MemGPT`), 08 (`MAST`, Scaling), 17 (`PrivacyLens`), & 19 (`GUM` Proactive Agents)  
**Builds On:** [T-08: Agent Hand-offs](./T-08-agent-handoffs.md) · [T-11: RAG](./T-11-rag.md) · [T-14: Security](./T-14-security.md)  
**Companion Modules:** [24-01](../../24-cs329z-additions/01-colbert-and-raptor-rag/README.md) · [24-02](../../24-cs329z-additions/02-rewoo-and-mast-scaling/README.md) · [24-05](../../24-cs329z-additions/05-contextual-integrity-and-privacy/README.md) · [24-06](../../24-cs329z-additions/06-proactive-agents-and-gum-memory/README.md)

---

## 🧠 The One-Line Idea
Production agents excel when retrieval scores tokens without dilution (`ColBERT MaxSim` + `RAPTOR`), planners decouple tool DAGs (`ReWOO`) and guard multi-agent misalignment (`MAST`), privacy checks enforce **norms rather than regexes** (`PrivacyLens`), and proactive helpers weigh user utility against interruption cost (`GUM`).

---

## 🌍 Real-World Analogy
1. **`ColBERT` & `RAPTOR` (`24-01`):** Instead of summarizing an entire manual into one average score (`DPR`), match each search keyword to its best sentence (`MaxSim`) across both detailed pages (`Level 0`) and chapter summaries (`Level 1+` `RAPTOR`).
2. **`ReWOO` & `MAST` (`24-02`):** Write a full errand checklist (`#E1`, `#E2`) in one shot instead of calling HQ after every stop (`ReWOO`), and audit whether workers repeated chores (`FM-1`), ignored peer blockers (`FM-2`), or shipped unverified (`FM-3`).
3. **`PrivacyLens` (`24-05`):** Knowing a coworker's surgery date isn't illegal inside an HR leave portal—it's only a leak when posted in `#general` Slack. Privacy depends on **who sends what to whom under which principle**.
4. **`Memory Stream` + `MemGPT` + `GUM` (`24-06`):** Like a thoughtful executive chief-of-staff who stores ranked notes (`Recency × Importance × Relevance`), swaps inactive binders to storage (`MemGPT`), never leaks bystanders' screens, and taps your shoulder **only when help value exceeds interruption annoyance**.

---

## 👀 What It Looks Like in Code
```python
# Mixed-initiative Horvitz utility gate (24-06) + Contextual Integrity gate (24-05)
net_u = hyp.confidence * benefit_if_helpful - (1.0 - hyp.confidence) * cost_if_false_alarm
decision = "PROACTIVE_SUGGEST" if (net_u > 0 and not hyp.contains_bystander_data) else "SILENT_NOOP"
```

---

## ❓ Self-Check Questions
1. *Why can a `PrivacyLens` check reject an outbound message that passed every SSN/email/phone regex filter (`PIIMiddleware`)?*
2. *Under Horvitz Mixed-Initiative utility, when should a proactive agent choose `BACKGROUND_PREP` instead of `PROACTIVE_SUGGEST`?*
