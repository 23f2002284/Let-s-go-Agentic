# Concept Card: T-02 · The ReAct Loop (Thinking Before Acting)

## 🧠 The One-Line Idea
ReAct is the heartbeat loop of an agent: **Reason** about what to do next → **Act** by calling a tool → **Observe** the real output → repeat until done.

## 🌍 Real-World Analogy
You're cooking a dish you've never made before. You read the next instruction (**Think**), add a pinch of spice (**Act**), taste the sauce (**Observe**), and then decide whether it needs salt or is ready to plate (**Think again**). You don't dump all ingredients blindfolded upfront — you adjust based on what actually happened.

## 🤔 Why Does This Matter in AI Agents?
Multi-step problems cannot be solved in one blind guess because step 2 depends on what step 1 discovered (like finding a workspace's quota before calculating its overage). ReAct turns an LLM into an adaptive problem-solver — as long as you cap iterations with `max_steps`!

## 👀 What It Looks Like in Code (10 lines max)
```python
for step in range(MAX_STEPS):
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)
    if not ai_msg.tool_calls:
        return ai_msg.content  # Done reasoning!
    for call in ai_msg.tool_calls:
        obs = tools[call["name"]].invoke(call["args"])
        messages.append(ToolMessage(content=str(obs), tool_call_id=call["id"]))
```

## ❓ The Question to Ask Yourself After
*What happens if the "Observe" step is missing — or if `MAX_STEPS` is missing when a tool keeps returning errors?*

## 🔗 Next Concept to Read
`T-03: Memory — What Agents Remember and Forget` ([T-03-memory.md](T-03-memory.md))
