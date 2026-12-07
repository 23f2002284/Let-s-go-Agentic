# Concept Card: T-20 · DeepAgents Harness (`write_todos`, Backends & Context Eviction)

## 🧠 The One-Line Idea
`create_deep_agent` gives long-horizon agents three core super-powers out of the box: a **live checklist** (`TodoListMiddleware` / `write_todos`), **pluggable virtual filesystems** (`StateBackend`, `FilesystemBackend`, `StoreBackend`, `CompositeBackend` + `FilesystemPermission`), and **automatic context eviction** (`/large_tool_results/`).

## 🌍 Real-World Analogy
Think of an **investigative detective with an evidence warehouse**:
- **`write_todos`** is the **case whiteboard** tracking every lead (`pending -> in_progress -> completed`).
- **`CompositeBackend` + `FilesystemPermission`** is the **building layout**: temporary sticky notes on today's desk (`StateBackend`), locked read-only case archives (`FilesystemBackend(virtual_mode=True)` + `deny` writes), and permanent precinct binders shared across cases (`StoreBackend`).
- **Context Eviction (`/large_tool_results/`)** is sending a 1,200-page phone dump straight to the evidence locker and handing the detective a 1-page index slip—then searching it with `grep(..., output_mode="content")` instead of carrying all 1,200 pages everywhere!

## 🤔 Why Does This Matter in AI Agents?
1. **Long-horizon focus:** Updating `todos` keeps multi-step migrations or audits on track without skipping steps.
2. **Safe filesystem access:** `CompositeBackend` isolates scratch files, real disk repos (with read/write/interrupt policies), and cross-thread memories behind one VFS API.
3. **Zero-overflow tool calls:** `FilesystemMiddleware` auto-evicts >20K-token tool outputs to `/large_tool_results/`, cutting prompt payload by >98% when paired with `grep(..., output_mode="content")` and windowed `read_file(offset, limit)`.

## 👀 What It Looks Like in Code (10 lines max)
```python
backend = CompositeBackend(
    default=StateBackend(),
    routes={"/repo/": FilesystemBackend(root_dir=REPO_DIR, virtual_mode=True),
            "/memories/": StoreBackend(namespace=lambda _rt: ("org", "rules"))},
)
agent = create_deep_agent(
    model=llm, backend=backend, store=InMemoryStore(),
    middleware=[TodoListMiddleware()],
    permissions=[FilesystemPermission(operations=["write"], paths=["/repo/**"], mode="deny")],
)
```

## ❓ The Question to Ask Yourself After
*Why does `grep` on an evicted `/large_tool_results/` file silently return only the file path unless `output_mode="content"` is passed — and how do `StateBackend`, `FilesystemBackend`, and `StoreBackend` differ across `thread_id`s?*

## 🔗 Next Concept to Read
`T-21: Skills (SKILL.md Progressive Disclosure) & BaseStore` ([T-21-skills-and-base-store.md](T-21-skills-and-base-store.md))
