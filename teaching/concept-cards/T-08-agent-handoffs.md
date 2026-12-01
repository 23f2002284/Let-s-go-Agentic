# Concept Card: T-08 · Agent Hand-offs — Passing the Baton

## 🧠 The One-Line Idea
A hand-off is a structured transfer of control and distilled context when one specialized agent finishes its phase and passes the baton to the next peer agent.

## 🌍 Real-World Analogy
A **4×100m Olympic relay race**. The sprinter doesn't just stop running and yell vaguely — they pass the **baton** cleanly inside the hand-off zone so the next runner hits full speed without dropping it or running backward.

## 🤔 Why Does This Matter in AI Agents?
Multi-agent workflows fail most often at the seams between agents: either too little context is passed (the next agent starts blind) or 50KB of raw noisy logs are dumped (wasting tokens and confusing the receiver). Explicit typed hand-off envelopes keep peer teams fast and debuggable.

## 👀 What It Looks Like in Code (10 lines max)
```python
@dataclass(frozen=True)
class HandoffEnvelope:
    correlation_id: str
    from_agent: str
    to_agent: str
    summary_context: str

await queue_to_reviewer.put(HandoffEnvelope("c1", "creator", "reviewer", draft))
```

## ❓ The Question to Ask Yourself After
*What must be inside a hand-off message so the receiving agent neither lacks critical facts nor drowns in irrelevant history?*

## 🔗 Next Concept to Read
`T-09: Human-in-the-Loop — When to Ask Permission` ([T-09-human-in-the-loop.md](T-09-human-in-the-loop.md))
