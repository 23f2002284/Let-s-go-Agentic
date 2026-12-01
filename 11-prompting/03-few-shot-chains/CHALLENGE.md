# Challenge 6.3: Dynamic Semantic Few-Shot Selector

> Saved for later — complete after finishing the core modules!

## Your Mission

Instead of stuffing *all* 50 few-shot examples into every prompt (wasting input tokens):
1. Expand `examples/ticket_classifier.yaml` to **12 diverse examples**.
2. Embed the examples in ChromaDB (or compute cosine similarity) and select only the **top-2 most similar examples** per incoming `user_input` at runtime before calling the LLM!
