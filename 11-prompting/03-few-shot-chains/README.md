# Phase 6.1.3 · External Few-Shot Chains (`03-few-shot-chains`)

Loads few-shot classification examples from `examples/ticket_classifier.yaml` at runtime and formats them via `FewShotChatMessagePromptTemplate` so domain experts can add edge-case examples without touching Python code.

## How to Run

```bash
python 11-prompting/03-few-shot-chains/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Load external YAML task + labeled examples, construct a `FewShotChatMessagePromptTemplate | llm` chain, and classify tricky tickets into exact single-word labels (`AUTH`, `WEBHOOKS`, `BILLING`, `OUT_OF_SCOPE`).
2. **What Can Go Wrong:**
   - **Hardcoded examples in `.py`:** Non-engineers can't improve edge-case accuracy without code deploys.
   - **Chatty classification output:** Without explicit `"Reply with ONLY the single label"` + consistent few-shot output format, LLMs add `"Category: AUTH because..."`.
3. **Success Criteria:**
   - All 4 test tickets match their exact expected label (`4/4 PASS`).

## What We Learned (Observed From Live Run)

- Loading `examples/ticket_classifier.yaml` at runtime classified all 4 edge-case queries (`AUTH`, `WEBHOOKS`, `BILLING`, `OUT_OF_SCOPE`) with zero chatty filler.
- Dynamic top-k semantic example selector challenge saved in [CHALLENGE.md](CHALLENGE.md).

