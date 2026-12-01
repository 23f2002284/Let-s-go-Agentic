# Concept Card: T-04 · Router Agents — The Traffic Controller

## 🧠 The One-Line Idea
A router agent inspects an incoming request and dispatches it to the single best specialized prompt, toolset, or cheaper/stronger model.

## 🌍 Real-World Analogy
A **hospital triage desk**. The triage nurse doesn't perform surgery or mix prescriptions — they ask two quick questions and route you to the Emergency Room, Pharmacy, or Billing desk. The routing decision itself prevents specialists from being flooded with the wrong work.

## 🤔 Why Does This Matter in AI Agents?
Giving one generalist prompt 40 tools and 10 pages of rules makes it slow, expensive, and confused. A fast router (often using structured `Literal[...]` output on a lightweight model) keeps each downstream specialist lean, accurate, and cheap.

## 👀 What It Looks Like in Code (10 lines max)
```python
class Route(BaseModel):
    intent: Literal["BILLING", "TECH_SUPPORT", "GENERAL"]

route = router_llm.with_structured_output(Route).invoke(user_query)
handlers = {"BILLING": billing_agent, "TECH_SUPPORT": tech_agent}
handler = handlers.get(route.intent, general_agent)
return handler.invoke(user_query)
```

## ❓ The Question to Ask Yourself After
*What happens if a router misclassifies an input — and how can a fallback route protect the user when confidence is low?*

## 🔗 Next Concept to Read
`T-05: Plan-and-Solve — Why Planning Matters` ([T-05-plan-and-solve.md](T-05-plan-and-solve.md))
