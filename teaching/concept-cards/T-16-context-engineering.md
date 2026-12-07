# Concept Card: T-16 · Context Engineering — Compaction, Eviction & KV Caching

## 🧠 The One-Line Idea
Keep your agent fast and under budget by **freezing the prompt prefix** (`SystemMessage + tool schemas`) for KV-cache hits, **offloading large tool blobs** (`>1,500` chars) to artifact files, and **evicting stale tool outputs** (`ClearToolUsesEdit` / `SummarizationMiddleware`) as turns grow.

## 🌍 Real-World Analogy
Think of a **chef's prep station**:
- **KV-Cache Prefix Stability** is keeping your staple spice rack and laminated recipe cards in the exact same order on the counter—if you move them every dish (putting `datetime.now()` in `SystemMessage`), the kitchen has to re-read everything from scratch.
- **Tool-Output Offloading & Eviction** is putting giant 50-lb flour sacks in the pantry (`artifacts/*.json`) and keeping only a 1-cup scoop + shelf label on the table (`[OFFLOADED_TO_ARTIFACT]`), clearing empty mixing bowls (`ClearToolUsesEdit`) once a course is done.

## 🤔 Why Does This Matter in AI Agents?
1. **Context bloat kills accuracy and latency:** Dumping 20KB–40KB SQL/log payloads into message history buries key facts ("lost in the middle") and multiplies input token bills on every subsequent turn.
2. **Volatile system prefixes destroy KV caching:** Putting dynamic timestamps, user IDs, or shifting tool lists at the front of the prompt invalidates cached prefix attention blocks on every turn.
3. **Prune catalogs deliberately:** `LLMToolSelectorMiddleware` trims large toolsets (`30 -> 3`), though for small fixed toolsets (`<= 8` tools) keeping tool schemas static maximizes KV-cache reuse.

## 👀 What It Looks Like in Code (10 lines max)
```python
@wrap_tool_call
def offload_large_outputs(request, handler):
    res = handler(request)
    if len(str(res.content)) > 1500:
        save_artifact(request.tool_call["id"], res.content)
        return ToolMessage(content=f"[OFFLOADED id={request.tool_call['id']}]", tool_call_id=res.tool_call_id)
    return res

agent = create_agent(
    model=llm, tools=tools, system_prompt=STATIC_PROMPT,  # volatile metadata goes in HumanMessage tail!
    middleware=[offload_large_outputs, ContextEditingMiddleware(edits=[ClearToolUsesEdit(trigger=1000, keep=1)])],
)
```

## ❓ The Question to Ask Yourself After
*Why should volatile timestamps or `request_id`s live at the tail of the latest `HumanMessage` instead of inside `SystemMessage`, and what is the trade-off between `LLMToolSelectorMiddleware` and KV-cache prefix stability?*

## 🔗 Next Concept to Read
`T-17: Dynamic Fan-Out (Send) & Command Routing` ([T-17-send-and-command.md](T-17-send-and-command.md))
