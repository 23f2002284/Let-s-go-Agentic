# Concept Card: T-01 · What Even Is a Tool?

## 🧠 The One-Line Idea
A tool is a named Python function (with a typed schema and clear docstring) that an LLM can ask your runtime to execute on its behalf.

## 🌍 Real-World Analogy
You're a **restaurant chef-manager** (the LLM). You don't grow the vegetables or drive the delivery van yourself — you write a clean order ticket ("deliver 5kg tomatoes to table prep") and hand it to your **sous-chef or courier** (the tool). The LLM only decides *which* ticket to write; Python actually runs the work.

## 🤔 Why Does This Matter in AI Agents?
By itself, an LLM is trapped inside a text box — it can only predict the next token. Tools give it **hands**: reading databases, calling APIs, doing exact math, or editing files. Without tools, you have a chatbot; with tools, you have an agent.

## 👀 What It Looks Like in Code (10 lines max)
```python
@tool
def get_weather(city: str) -> str:
    """Look up current weather for a city."""
    return WEATHER_API[city]

llm_with_tools = llm.bind_tools([get_weather])
ai_msg = llm_with_tools.invoke("Weather in Tokyo?")
if ai_msg.tool_calls:
    result = get_weather.invoke(ai_msg.tool_calls[0]["args"])
```

## ❓ The Question to Ask Yourself After
*Can you name 3 tools a "travel booking agent" would need — and what would go wrong if one of them had a vague docstring?*

## 🔗 Next Concept to Read
`T-02: The ReAct Loop — Thinking Before Acting` ([T-02-react-loop.md](T-02-react-loop.md))
