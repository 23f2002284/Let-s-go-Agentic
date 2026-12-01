# Challenge 6.6: Combined Semantic + Episodic Working Memory

> Saved for later — complete after finishing the core modules!

## Your Mission

Combine **all three memory types** (`01-summarization-memory` + `02-vector-long-term` + `03-episodic-memory`) into one agent loop where:
1. Recent turns stay in rolling summary buffer,
2. User facts come from ChromaDB (`user_id` filtered), and
3. Past failure lessons come from `episodes.jsonl` — logged at the start of every turn!
