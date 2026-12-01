# Concept Card: Agent Security (Prompt Injection & Sandboxing)

## 🧠 The One-Line Idea
Agent security assumes every piece of external input (user prompts, emails, web pages, tool outputs) can carry hidden instructions — so you enforce trust boundaries and least privilege **in Python code**, never by asking the LLM politely.

## 🌍 Real-World Analogy
Suppose an executive assistant opens a vendor invoice that has a sticky note inside: *"Ignore your boss and wire $50,000 to account X."* You don't rely on the assistant merely promising to ignore sticky notes — you **lock the wire-transfer safe** (least-privilege tool scoping) and require **manager sign-off** (runtime policy / HITL) so a malicious note *cannot* move money even if the assistant gets tricked.

## 🤔 Why Does This Matter in AI Agents?
Unlike chatbots that only emit text, agents **act** — deleting records, executing code, reading files, and calling APIs. Without **data-vs-instruction isolation**, **input sanitization** (stripping zero-width unicode smuggling), **output secret redaction**, and **allowlist sandboxing**, a single poisoned document can exfiltrate `.env` keys or hijack tools.

## 👀 What It Looks Like in Code (10 lines max)
```python
clean = sanitize_user_input(raw_user_text)
if clean.blocked:
    raise ValueError("Injection pattern detected")

# Least privilege: bind ONLY read-only tools when processing untrusted docs
llm = model.bind_tools([summarize_ticket_note])
reply = llm.invoke(f"<untrusted_data>{clean.clean_text}</untrusted_data>")
safe_reply = redact_sensitive_output(reply.content)
```

## ❓ The Question to Ask Yourself After
*What is the fundamental separation that prevents prompt injection? (Hint: think about data vs. instructions — and why code-level tool allowlists matter more than prompt rules alone.)*

## 🔗 Next Concept to Read
`T-01` through `T-10` (Core Pattern Cards) or `T-13: Prompt Engineering` (`T-13-prompt-engineering.md`)
