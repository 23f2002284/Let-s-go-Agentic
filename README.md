# Agentic Concepts & Patterns

A structured, hands-on guide and codebase exploring AI Agent architectures, patterns, and implementations using **LangChain**, **LangGraph**, and **Google Gemini** (`gemini-2.5-flash` / `gemini-2.5-pro`).

---

## 🛠 Prerequisites & Setup

### Environment Requirements
- Python 3.10+
- `GEMINI_API_KEY` set in environment or `.env` file

### Setup Instructions
1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create `.env` file:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

---

## 🚀 Learning Roadmap & Master Plan

### Phase 1: Core Fundamentals & Building Blocks
1. **LLM Calls & Tool Calling (Function Calling)**
   - Understanding simple generation vs. structured output.
   - Defining tool schemas (JSON Schema / Pydantic models).
   - Implementing a basic execution loop where an LLM calls local Python functions.
2. **The ReAct Pattern (Reasoning + Acting)**
   - Building a ReAct agent loop from scratch (`Thought -> Action -> Observation -> Thought`).
   - Implementing prompt engineering strategies for self-reflection and decision making.
3. **Memory & State Management**
   - Context window management (summarization, sliding context window, message truncation).
   - Short-term memory (conversation history) vs. long-term memory (vector databases / key-value stores / knowledge graphs).

---

### Phase 2: Agent Architecture Patterns
4. **Router & Intent Classifier Agents**
   - Directing queries to specialized prompt paths, toolsets, or sub-agents based on user input.
5. **Planning & Decomposition (Plan-and-Solve)**
   - Explicit planning step before execution (e.g., Tree-of-Thought, Task Decomposition).
   - Replanning based on dynamic tool execution feedback.
6. **Reflection & Self-Correction (Evaluator-Optimizer Loop)**
   - Critic/Reflection loops for self-correction (e.g., code generation + unit test verification loop).
   - Output validation and iterative refinement.

---

### Phase 3: Multi-Agent Systems
7. **Hierarchical & Orchestrated Multi-Agent Networks**
   - Orchestrator-Worker pattern (Leader assigns tasks to specialized worker agents).
   - Sequential (pipeline) multi-agent workflows.
8. **Collaborative & Conversational Multi-Agent Systems**
   - Group Chat / Debate agent architectures (e.g., Creator, Critic, Verifier interacting in shared state).
   - Hand-offs and message passing conventions between independent agents.

---

### Phase 4: Production, Control & Safety
9. **Human-in-the-Loop (HITL) & Safety Guardrails**
   - Approval workflows for sensitive/destructive tool execution.
   - Guardrails for input/output sanitization and policy enforcement.
10. **Stateful Workflows & Persistence**
    - Checkpointing state for resumption, time-travel, and debugging.
    - Graph-based orchestration execution (e.g., deterministic state graphs).

---

## 📂 Proposed Repository Structure

```text
agentic concepts/
├── README.md
├── requirements.txt
├── .env.example
├── 01-fundamentals/
│   ├── 01-tool-calling/
│   ├── 02-react-loop-from-scratch/
│   └── 03-memory-management/
├── 02-agent-patterns/
│   ├── 01-router-agent/
│   ├── 02-plan-and-solve/
│   └── 03-reflection-and-critique/
├── 03-multi-agent/
│   ├── 01-orchestrator-workers/
│   └── 02-agent-hand-offs/
└── 04-production-and-control/
    ├── 01-human-in-the-loop/
    └── 02-stateful-graphs/
```
