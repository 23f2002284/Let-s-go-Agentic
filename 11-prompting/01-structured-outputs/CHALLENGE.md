# Challenge 6.1: Self-Healing Schema Retry Loop

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Create a `ValidationError`-prone schema (for example, require `action_items` total characters `<= 120` or require `dlq` tag when `category == "webhooks"` via `@model_validator`).
2. Wrap `triage_incident` in a **max-2-attempt repair loop**: if `parsing_error` occurs, feed the exact Pydantic `ValidationError` message back to the LLM and ask it to fix only the invalid field!
