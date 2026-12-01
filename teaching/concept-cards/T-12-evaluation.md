# Concept Card: Evaluation & Testing AI Agents

## 🧠 The One-Line Idea
Evaluation is how you measure an agent's reliability systematically across tools, reasoning trajectories, and final answers — instead of guessing by vibes.

## 🌍 Real-World Analogy
Think of testing a **line cook** before opening night. First you check their **knives and scales** (unit-testing tools: deterministic, zero LLM calls). Next you watch **how they follow the recipe steps** (trajectory eval: did they check inventory before plating?). Finally, a **head chef tastes the dish against the recipe card** (LLM-as-Judge) and tracks scores across menu tweaks (regression suite).

## 🤔 Why Does This Matter in AI Agents?
Agent outputs are non-deterministic, so `assert output == expected` breaks on valid wording differences. Worse, a lucky final sentence can hide broken tool calls or subtle hallucinations. Separating evaluation into four layers — **deterministic tool tests**, **rubric-based LLM judges**, **tool trajectory checks**, and **versioned regression suites** — lets you ship prompt and model changes with confidence.

## 👀 What It Looks Like in Code (10 lines max)
```python
class JudgeVerdict(BaseModel):
    reasoning: str           # Force step-by-step check before scoring
    faithfulness_score: int  # 1-5 strictly against reference context
    hallucinated: bool

judge = llm.with_structured_output(JudgeVerdict)
verdict = judge.invoke(f"Context: {docs}\nQuestion: {q}\nAnswer: {ans}")
assert not verdict.hallucinated and verdict.faithfulness_score >= 4
```

## ❓ The Question to Ask Yourself After
*Why can't you just use `assert output == expected_answer` to test an agent?*

## 🔗 Next Concept to Read
`T-13: Prompt Engineering — Talking to an LLM Like a Professional` (`T-13-prompt-engineering.md`)
