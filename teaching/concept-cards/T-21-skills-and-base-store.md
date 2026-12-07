# Concept Card: T-21 · `SKILL.md` Progressive Disclosure & `BaseStore`

## 🧠 The One-Line Idea
Scale agents to dozens of capabilities and persistent user preferences without prompt bloat by storing **SOPs in `SKILL.md` packs** (loaded on demand via progressive disclosure) and **cross-thread memories in `BaseStore` / `/memories/AGENTS.md`**.

## 🌍 Real-World Analogy
Think of a **hospital specialist with laminated pocket cards and a patient chart**:
- **Progressive Disclosure (`SKILL.md`):** Instead of memorizing 80 thick procedure manuals at the start of every shift (`system_prompt`), the doctor keeps a tiny **table of contents** (`name + description` from YAML frontmatter) in their pocket and opens the full `SKILL.md` binder *only* when that exact case walks in.
- **`BaseStore` / `/memories/AGENTS.md`:** A permanent cross-visit chart (`StoreBackend` + hierarchical namespaces like `("sql-ops", "team-memory")`) that survives new `thread_id`s and tells the doctor your allergies and team conventions from day one.

## 🤔 Why Does This Matter in AI Agents?
1. **Prompt budget at scale:** 50 skills × 50-token frontmatter = 2,500 tokens upfront vs 100,000+ tokens if all SOPs were pasted into `system_prompt`.
2. **Scoped cross-thread persistence:** `BaseStore` (`InMemoryStore` with semantic vector search + `StoreBackend` `/memories/`) cleanly separates ephemeral chat state (`thread_id`) from durable preferences (`user_id` / `team_id`).
3. **Layered governance:** `SkillsMiddleware` supports layered overrides (base -> user -> project, last wins) and `FilesystemPermission` keeps `/skills/` read-only at runtime.

## 👀 What It Looks Like in Code (10 lines max)
```python
backend = CompositeBackend(
    default=StateBackend(),
    routes={"/skills/": FilesystemBackend(root_dir=SKILLS_DIR, virtual_mode=True),
            "/memories/": StoreBackend(namespace=lambda _rt: ("sql-ops", "team"))},
)
agent = create_deep_agent(
    model=llm, backend=backend, store=InMemoryStore(), checkpointer=MemorySaver(),
    skills=["/skills/"], memory=["/memories/AGENTS.md"],
)
```

## ❓ The Question to Ask Yourself After
*How does `SKILL.md` progressive disclosure keep prompt size flat as you add 50+ skills — and how do `MemoryMiddleware` (`/memories/AGENTS.md`) and native `BaseStore` semantic search (`store.search`) complement each other?*

## 🔗 Next Concept to Read
`T-22: Hybrid RAG (BM25 + RRF) & Multimodal Loops` ([T-22-hybrid-rag-and-multimodal.md](T-22-hybrid-rag-and-multimodal.md))
