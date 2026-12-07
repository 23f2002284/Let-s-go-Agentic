# Quest 4 · Router Agent (`01-router-agent`)

Implements an **Intent Classification Router** (`RouterAgent`) that outputs structured JSON (`route`, `confidence`, `reasoning`) and dispatches queries to specialized handler functions.

## Files

- `main.py` — Classifies queries into `customer_support`, `technical_support`, `sales`, or `general` using `response_mime_type="application/json"`.

## How to Run

```bash
python 02-agent-patterns/01-router-agent/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Route incoming requests deterministically to the narrowest specialist handler based on structured classification.
2. **What Can Go Wrong:**
   - Misclassification sends urgent/billing queries to generic small-talk handlers.
   - Ambiguous queries get forced into a guess when `confidence` is ignored.
3. **Success Criteria:**
   - Every query maps to a valid allowed route with logged confidence and reasoning.
