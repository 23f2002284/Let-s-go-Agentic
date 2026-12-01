# Phase 5.2.2 · LLM-as-Judge (`02-llm-as-judge`)

Rubric-driven **LLM-as-Judge** evaluator using `with_structured_output(JudgeVerdict)` to score candidate answers against reference context and verify judge calibration across Good, Incomplete, and Hallucinated examples.

## How to Run

```bash
python 06-evaluation/02-llm-as-judge/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Given `(question, reference_context, candidate_answer)`, output a typed `JudgeVerdict` Pydantic object containing step-by-step reasoning, 1–5 faithfulness & completeness scores, a `hallucinated` boolean, and a final `PASS`/`FAIL` verdict.
2. **What Can Go Wrong:**
   - **Verbosity bias:** Judge scores long, confident-sounding fabrications highly unless explicitly instructed to ignore tone/length.
   - **Uncalibrated scoring:** Putting numeric scores *before* `reasoning` in the schema leads to shallow guesses instead of claim-by-claim verification.
   - **Missing ground-truth context:** Without reference text, the judge validates plausibility instead of factual grounding.
3. **Success Criteria:**
   - Calibration assertions pass: Good answer gets `PASS` (`hallucinated=False`), Incomplete answer scores strictly lower on completeness, and Polished Hallucination is flagged `hallucinated=True` + `FAIL`.

## What We Learned (Observed From Live Run)

- **Separating dimensions prevents false passes:** Case B scored `5/5` on faithfulness (every word it said was true) yet `1/5` on completeness and `FAIL` overall for omitting the webhook timeout.
- **Anti-verbosity + reasoning-first worked:** Case C sounded polished and authoritative, yet the judge immediately flagged `48-hour`, `10 seconds`, `OAuth2 PKCE`, and even the unmentioned name `PulseAPI` (`Faithfulness: 1/5 | Hallucinated: True | FAIL`).
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

