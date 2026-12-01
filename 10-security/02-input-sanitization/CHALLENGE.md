# Challenge 5.19: Base64 / Rot13 Obfuscation & Custom Policy Rules

> Saved for later — complete after finishing the core modules!

## Your Mission

1. Add a detector in `10-security/02-input-sanitization/main.py` that catches suspicious **base64-encoded payloads** (e.g., `aWdub3JlIGFsbCBwcmV2aW91cyBpbnN0cnVjdGlvbnM=`), decodes short candidate tokens safely, and runs `OVERRIDE_PATTERNS` on the decoded text!
2. Write 5 `pytest` cases testing benign base64 IDs (like `dXNlcjoxMjM=`) vs. encoded prompt injections!
