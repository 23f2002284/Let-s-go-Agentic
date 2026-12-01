# Concept Card: Prompt Engineering & Structured Outputs

## 🧠 The One-Line Idea
Prompt engineering is the craft of treating instructions, schemas, and examples like versioned software interfaces — typed with Pydantic, templated with strict variables, and backed by external few-shot examples.

## 🌍 Real-World Analogy
Writing a **job description and intake form** instead of shouting vague requests across a hallway. A vague prompt (*"Summarize this"*) gets unpredictable essays. A structured contract (exact fields, enum choices, Jinja2 template variables, and 3 concrete examples) gets consistent, parseable work every time.

## 🤔 Why Does This Matter in AI Agents?
Downstream code cannot reliably consume free-form paragraphs (`"Maybe severity is kinda high?"`). Using **Pydantic `with_structured_output`**, **versioned YAML + Jinja2 templates**, and **external `.yaml` few-shot banks** turns fragile prompt strings into testable, rollback-ready engineering components.

## 👀 What It Looks Like in Code (10 lines max)
```python
class Triage(BaseModel):
    severity: Literal["critical", "high", "medium", "low"]
    summary: str

spec = load_prompt("incident_triage")  # picks latest semver YAML
sys_msg, usr_msg = render_prompt(spec, alert_text=raw_alert)
report = llm.with_structured_output(Triage).invoke([
    SystemMessage(content=sys_msg), HumanMessage(content=usr_msg)
])
```

## ❓ The Question to Ask Yourself After
*Rewrite this vague prompt to be production-grade: "Summarize this text."*

## 🔗 Next Concept to Read
`T-14: Security — When Agents Can Be Tricked` (`T-14-security.md`)
