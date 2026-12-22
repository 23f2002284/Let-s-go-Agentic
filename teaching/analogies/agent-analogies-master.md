# Agent Analogies Master Playbook

All core AI Agent concepts mapped to vivid, code-free real-world analogies — ideal for teaching a friend or answering system-design interviews intuitively.

| # | Concept | Real-World Analogy | Core Mental Model |
|---|---|---|---|
| **T-01** | **Tool Calling** | Restaurant Chef-Manager | LLM writes the order ticket; Python executes the work |
| **T-02** | **ReAct Loop** | Cooking a New Recipe | Think → Act → Taste (Observe) → Adjust next step |
| **T-03** | **Memory** | Doctor's Office | Today's chat (short-term), medical chart (DB), med school (weights) |
| **T-04** | **Router Agents** | Hospital Triage Desk | Classify intent quickly and route to lean specialists |
| **T-05** | **Plan-and-Solve** | Road-Trip Navigator | Plot route upfront; replan only when a road closes |
| **T-06** | **Reflection** | Writer + Morning Editor | Separate Creator from Critic; loop until quality passes |
| **T-07** | **Orchestrator-Worker** | Film Director + Crew | Delegate self-contained briefs to parallel specialists |
| **T-08** | **Agent Hand-offs** | 4×100m Relay Race | Pass a structured baton of distilled context cleanly |
| **T-09** | **Human-in-the-Loop** | Finance Intern + VP Sign-Off | Autonomous prep; human approval before irreversible actions |
| **T-10** | **Stateful Graphs** | Video Game Save Points | Checkpoints let long runs pause, resume, and rewind |
| **T-11** | **RAG** | Open-Book Exam | Search the index + highlight pages instead of memorizing |
| **T-12** | **Evaluation** | Line Cook Tasting & Tests | Check knives (unit), steps (trajectory), taste (LLM judge) |
| **T-13** | **Prompt Engineering** | Job Description & Intake Form | Versioned templates + schemas beat vague instructions |
| **T-14** | **Security** | Sticky Note in a Vendor Invoice | Lock the safe in code; untrusted text is data, never commands |
| **5.3** | **Async & Streaming** | Short-Order Kitchen | Start 3 pans at once (`gather`) and serve warm plates live |
| **5.4** | **Observability** | Flight Black Box & Receipt | Traces show every node; callbacks meter exact cost/latency |
| **5.5** | **MCP & Real Tools** | USB-C Port for Tools | Standardize how any agent plugs into external tools/servers |
| **6.4** | **Router + Semantic Cache** | Triage Nurse + FAQ Binder | Cheap model for easy questions; instant $0 hit for repeats |
| **T-18** | **Durable HITL & Sagas** | Notarized Escrow Closing | Vaulted `interrupt()` survives restarts; LIFO rollbacks + receipt keys prevent double-charges |
| **05-04** | **Hybrid BM25 + RRF & Parent-Child** | Book Index + Semantic TOC | Exact-code index (`BM25`) + concept search (`Dense`) fused via RRF, reading the full chapter (`Parent`) |
| **07-04** | **LangGraph Streaming Modes** | Kitchen Pass + Ticker Tape | `"messages"` streams words live, `"updates"` logs finished dishes, `"custom"` pushes `%` progress from sub-stations |
| **12-04** | **LangGraph `BaseStore`** | Classroom Notebook vs Student Dossier | Checkpointer is today's whiteboard (`thread_id`); `BaseStore` is the permanent student dossier shared across semesters |
| **15-01** | **`create_agent` & Middleware** | Airport Security Layers | Each decorator wraps the model/tool loop like an onion layer: prompt shaping, telemetry, and policy gates |
| **15-02** | **Resilience & PII Middleware** | Surge Protector + Privacy Redactor | `ToolRetry` & `ModelFallback` ride out brownouts; `PIIMiddleware` blacks out SSNs/cards before they leave the building |
| **T-15** | **`ToolRuntime` & `Command` Tools** | Keycard Badge Reader | Server injects `tenant_id`/`role` from the badge (`runtime.context`), invisible to the LLM's tool form |
| **T-16** | **Context Engineering & KV Caching** | Chef's Prep Station | Staple spices stay fixed at front (KV prefix); 50-lb sacks go in the pantry (`artifacts/`), leaving only shelf labels |
| **15-05** | **`ProviderStrategy` vs `ToolStrategy`** | Stenciled Form vs Validated Intake Clerk | `ProviderStrategy` forces the exact stencil at generation; `ToolStrategy` checks math & sends bad forms back for correction |
| **16-01** | **Dynamic `Send(...)` Map-Reduce** | Pop-Up Inspection Booths | Spin up exactly $N$ parallel inspectors at runtime based on how many crates arrive, then merge clipboards via a reducer |
| **T-17** | **`Command` Routing & `Command.PARENT`** | Direct Transfer + Red Phone | Specialist updates the chart & transfers directly (`Command(goto=...)`), or hits the red phone from a clinic (`Command.PARENT`) |
| **16-03** | **Subgraphs & Composition** | Cleanroom Lab vs Shared Whiteboard | Shared schemas write to the main board; private schemas pass only clean lab results through an airlock (`adapter`); `checkpointer=True` keeps the lab's own save point |
| **T-19** | **Subgraphs & Functional API** | Recipe with Sealed Prep-Steps | `@entrypoint` replays the recipe from the top, grabbing already-sealed `@task` bowls from the fridge without re-cooking |
| **16-05** | **`RemainingSteps` Guard** | Pilot's Fuel Reserve Warning | Don't fly until empty (`GraphRecursionError`); pivot to landing (`synthesize_brief`) at `remaining_steps <= 2` while you still have fuel to touch down |
| **17-01** | **DeepAgents & `write_todos`** | Contractor's Live Checklist | Instead of winging a multi-file remodel from memory, the foreman writes a live whiteboard checklist and checks items `in_progress -> completed` |
| **17-02** | **DeepAgents `CompositeBackend`** | Desk, Glass Vault & Shared Filing Cabinet | `/scratch/` stays on today's desk (`StateBackend`), `/repo/` sits behind locked display glass (`FilesystemPermission`), `/memories/` lives in the shared archive (`StoreBackend`) |
| **T-20** | **DeepAgents Eviction (`/large_tool_results/`)** | Evidence Locker + Index Slip | Huge 120KB logs go straight into the locker (`/large_tool_results/`); the agent searches them cleanly with `grep(output_mode="content")` |
| **17-04** | **`SubAgent` (`isolated` vs `fork`) & `CompiledSubAgent`** | Contractors, Partner & Lab Machine | `isolated` gets a clean one-page brief; `fork` joins the meeting with full context; `CompiledSubAgent` is a custom calibrated test rig |
| **T-21** | **`SKILL.md` Progressive Disclosure & `/memories/`** | Pocket TOC + Permanent Patient Chart | Only `name + description` loads upfront; full `SKILL.md` SOP opens on demand, while `/memories/AGENTS.md` travels across threads |
| **17-06** | **Per-Tool `interrupt_on` & Sandboxes** | Senior Mechanic Sign-Off + Blast-Proof Bay | Reads run free; file edits & shell commands pause in the blast bay (`LocalShellBackend`) so a human can `approve`, tweak (`edit`), or `reject` |
| **18-01** | **Multimodal Vision & PDF Extraction** | Eyes + Calculator Audit | Send raw PNGs (`type="image"`) and PDFs (`type="file"`) straight to Gemini, then double-check extracted totals with Python math |
| **T-22** | **Hybrid RAG & Browser QA Loops** | Cockpit Instruments + Windows | `BM25 + Dense` RRF finds exact codes + meaning; Playwright pairs DOM selectors (`instruments`) with screenshots (`windows`) |
| **18-03** | **FastAPI SSE Agent Server** | Live Radio Broadcast + Callback Desk | `astream_events` broadcasts tokens live over SSE; `interrupt()` puts callers on hold (`AsyncSqliteSaver`) until `POST /resume` calls back in |
| **T-23** | **Test-Time Search, `PDR` & `RLM` REPL** | Four Detectives + Locked Filing Room | Keep 200KB logs out of context in Python (`RLM`), vote on execution results (`MBR-Exec`), reduce pairwise (`PDR`), and dry-run 1 step before acting |
| **T-24** | **Reliability (`pass^k`), Mutants & Trace Forensics** | Pharmacy Dispenser + Density-Diff Forensics | `pass^k` exposes all-$k$ reliability cliffs (`p^k`), mutant audits catch `1.0`-scoring defective cheats calibrated by `macro_mcc`, and `Hodoscope`/`Docent` surface rare anomalies & timeout traps |
| **12-05 (`T-21+`)** | **Online Skill Induction (`ASI`), `Mem0` CRUD & `TroVE`** | Chef's Living Recipe Binder + Pantry Whiteout | Overwrite/delete stale rules (`Mem0` CRUD), promote proven prep routines into typed kitchen tools *only* after health/taste tests (`SkillWeaver`), write warning notes from burns (`ReasoningBank`), and toss unused gadgets (`TroVE`) |
| **T-25** | **Programmatic Tools, Unified Diffs & Credential Brokering** | Bank Vault Subcontractor | Batch loops in a Python sandbox (`CodeAct`), patch via line-number-free diff context (`61%` vs `20%`), heal crashed tool turns (`tool_call_id`), and swap `MCP_API_KEY` for `UPSTREAM_SECRET` outside the sandbox |
| **10-04 (`T-14+`)** | **`AI Control`, Dual-Agent Isolation & Earned Autonomy** | Cleanroom Airlock + Driver's License Points | Keep issue readers in an airlock away from release levers (`OpenShell`), beware noisy 1%-FPR smoke detectors (`48%` precision!), and grant higher speed limits (`Levels 1–5`) only after clean verified runs |
| **T-26** | **Agent `SFT`, `Dr. GRPO`, `Async RL` & `TITO`** | Chess Player Reviewing Own Move Codes | Grade *only* your own moves (`m_t=1`), keep exact move notation (`TITO`) instead of re-translating strings, remove grading biases (`Dr. GRPO`), and clip outdated tape ratios (`PPO`/async staleness) |
| **T-27** | **Corrective RAG (`CRAG`) & `Self-RAG`** | Senior Medical Researcher's Brief | Check the local hospital binder first, highlight key sentences if `CORRECT`, search external PubMed only when zero binder pages match (`CRAG`), and enforce `Retrieve?`, `IsRel`, `IsSup`, `IsUse` checkpoints (`Self-RAG`) |
| **T-28** | **LangGraph Production Internals, Full-Spec `FastMCP` & Dynamic Prioritization** | Air Traffic Control Hub Tower | Replay radar from any checkpoint (`update_state` time-travel), absorb radio static (`RetryPolicy`), reuse bulletins (`CachePolicy`), isolate `ops__`/`billing__` radios + `@mcp.resource` charts, and re-score storm-hour runways (`value * urgency / (effort * risk)`) |
| **T-29** | **Declarative `DSPy`, `MIPROv2` & `GEPA` Optimization** | PyTorch + Film-Room Coach | Declare *what* via `Signature`, separate *how* (`Module`), and let `GEPA` inspect game-tape failures (`GEPAFeedbackMetric`) to evolve crisp Pareto-optimal instructions |
| **T-30** | **Data Flywheels, `4-Tuple` Evals, Criteria Drift & `AutoLibra`** | Driving Test Track + Dashcam Board | Lock down tasks (`Request`, isolated `Env`, `Stop`, `Verifier`), catch rubric blind spots after inspecting real dashcams (`Criteria Drift`), and convert margin notes into binary rules (`AutoLibra`) |
| **T-31** | **Contextual Integrity, `MAST`, `ColBERT` & Proactive `GUM`** | Chief of Staff + Precision Index | Match exact token clues (`MaxSim`) across summaries (`RAPTOR`), draft `#E1` errand DAGs (`ReWOO`), spot worker misalignment (`MAST`), guard sharing norms (`PrivacyLens`), and interrupt only when utility beats annoyance (`GUM`) |
