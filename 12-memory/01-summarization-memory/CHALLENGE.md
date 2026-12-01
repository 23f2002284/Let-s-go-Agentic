# Challenge 6.4: Token-Budget Summarizer (tiktoken / Gemini Count)

> Saved for later — complete after finishing the core modules!

## Your Mission

Replace the approximate `SUMMARIZE_THRESHOLD_CHARS` check in `12-memory/01-summarization-memory/main.py` with **actual token counting** using `llm.get_num_tokens_from_messages(self.recent_messages)` so compression triggers cleanly at `max_tokens=250`!
