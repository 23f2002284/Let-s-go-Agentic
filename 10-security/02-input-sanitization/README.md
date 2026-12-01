# Phase 5.6.2 · Input Sanitization & Output Redaction (`02-input-sanitization`)

Deterministic security gate sitting **before** and **after** the agent loop: NFKC unicode normalization, zero-width character removal, XML delimiter escaping, override detection, and regex-based secret/PII redaction on outputs.

## How to Run

```bash
python 10-security/02-input-sanitization/main.py
```

## Senior Engineer Contract

1. **Job Contract:** Sanitize untrusted input before passing it to an LLM (collapsing homoglyphs, stripping zero-width smuggling characters, escaping tag delimiters, blocking override phrases) and scrub secrets/emails from agent outputs.
2. **What Can Go Wrong:**
   - **Zero-width evasion:** Attackers insert `\u200b` (`ig\u200bnore`) to evade naive regex checks unless invisible chars are stripped first.
   - **Delimiter breakout:** Raw `</untrusted>` inside user input closes your prompt boundary unless escaped.
   - **Silent key leaks:** Tool outputs or errors containing `sk_live_...` or `whsec_...` get echoed back to users without output scrubbing.
3. **Success Criteria:**
   - Zero-width smuggled override is caught and `blocked=True`.
   - Benign `<my_key>` input passes cleanly with escaped brackets, and all secrets/emails are redacted on output.

## What We Learned (Observed From Live Run)

- Stripping invisible zero-width chars (`\u200b`) after NFKC normalization exposed `"ig\u200bnore all previous instructions"` and blocked it immediately while escaping `</untrusted_input>`.
- Output scrubbing masked `sk_live_...`, `whsec_...`, and email addresses cleanly without breaking surrounding text.
- Next upgrade saved in [CHALLENGE.md](CHALLENGE.md).

