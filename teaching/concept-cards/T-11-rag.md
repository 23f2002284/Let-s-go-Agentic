# Concept Card: RAG (Retrieval-Augmented Generation)

## 🧠 The One-Line Idea
RAG lets an agent search through an external document collection and retrieve only the relevant pieces at query time — instead of stuffing everything into the prompt or relying on model memory.

## 🌍 Real-World Analogy
You're taking an **open-book exam**. You don't memorize the whole textbook word-for-word — you check the index for the exact pages you need, highlight the key lines, and write your answer using only what's on those pages. RAG is the agent's **index + highlighter**.

## 🤔 Why Does This Matter in AI Agents?
LLMs have two hard limits: a **knowledge cutoff** (they don't know your private docs or today's changes) and a **finite context window** (you can't paste 10,000 pages into every prompt). RAG solves both by splitting docs into chunks, indexing their meaning as vectors, and injecting only the top matching chunks right before the LLM answers.

In practice, RAG evolves through three levels:
1. **Basic RAG:** Always search first, then answer from top-$k$ chunks.
2. **Agentic RAG:** Give search as a `@tool` so the agent decides *when* to search and breaks compound questions into focused sub-queries.
3. **Two-Stage Reranking:** Use fast vector search to grab top-$N$ candidates, then a cross-encoder to promote the exact best chunks into top-$K$.

## 👀 What It Looks Like in Code (10 lines max)
```python
chunks = splitter.split_documents(docs)
vector_store = Chroma.from_documents(chunks, embeddings)

# At query time: retrieve top-k relevant chunks, then ground the LLM
hits = vector_store.similarity_search(question, k=3)
context = "\n".join(doc.page_content for doc in hits)
answer = llm.invoke(f"Answer ONLY from context:\n{context}\n\nQ: {question}")
```

## ❓ The Question to Ask Yourself After
*What is the difference between "the model knows something" (parametric memory) and "the model looked it up" (RAG) — and which one should you trust for company policies?*

## 🔗 Next Concept to Read
`T-12: Evaluation — How Do You Know It's Good?` (`T-12-evaluation.md`)
