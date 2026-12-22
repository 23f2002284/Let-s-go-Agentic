# Start Here: A Beginner's Plain-English Guide to ClaimFlow Desk & LangGraph

> **Read this before opening a single `.py` file.** No prior LangGraph knowledge is assumed.

---

## 1. What Are We Actually Building?

We are building **ClaimFlow Desk** — a miniature, real-world **financial claims & vendor payout system** inside a company.

Imagine someone emails the finance team:

> *"Hi, please pay Acme Cloud Ltd $18,500 for invoice INV-9042 — Q4 server hosting. Urgent, need it today."*

In a real company, you can **never** just blindly send $18,500. A safe desk has to:
1. **Read** the messy request and extract structured facts (who, how much, currency, invoice ID, reason).
2. **Keep an unerasable audit trail** of every check, warning flag, and risk score.
3. **Apply company rules** — tiny claims can be fast-tracked; sketchy claims get rejected; borderline claims go through a draft-and-review loop until the compliance justification is solid.
4. **Run several independent checks in parallel** (sanctions list, duplicate invoice check, vendor tier, country risk, board policy) so you aren't waiting one by one.
5. **Pause and wait for a real human manager** (or *two* humans for big payouts over $10,000) — even if waiting takes 3 days and the server restarts in between.
6. **Rewind time when a mistake happens** ("Wait, we scored Claim #402 wrong! Let's fix the score before approval and replay only the remaining steps — without paying to re-run everything from the start").
7. **Execute the actual payout in its own isolated room** — and if step 2 of wiring money fails after step 1 reserved the funds, **automatically undo step 1** (rollback) and hand it off to manual reconciliation.
8. **Run safely in production** — remember risky vendors across future claims (without mixing up Company A's data and Company B's data!), retry flaky network lookups safely *without* ever accidentally wiring money twice, cache unchanging policy lookups, stop gracefully if a loop takes too many steps, and write a clean executive memo.

---

## 2. Why Can't We Just Write Normal Python Functions?

You *could* write a 100-line Python script with `if/else` statements and a `for` loop. It works fine for a toy demo — and then breaks horribly in real life:

| What goes wrong with a plain Python script | Real-world consequence |
| :--- | :--- |
| Script crashes on step 7 of 9 | You lose all progress and redo steps 1–6 (wasting time, API money, or repeating payments). |
| You call `input()` to wait for a VP's approval | The Python process freezes in RAM. If the container restarts overnight, the approval is gone forever. |
| Step 5 retries after a network timeout | If step 5 sent a wire transfer, you just paid the vendor **twice**. |
| Two checks run at the same time and both save to `state["flags"]` | One check silently overwrites the other check's warning flag. |
| You ask an AI coding assistant to write a 300-line workflow | It looks clean and runs with zero syntax errors — yet secretly loops forever, double-runs a payment during resume, or leaks Tenant A's history to Tenant B. |

**LangGraph exists specifically to solve these architecture problems** — turning messy, long-running, LLM-powered workflows into explicit, inspectable, pause-able, recoverable state machines.

---

## 3. LangGraph in Plain English (The Office Analogy)

Think of LangGraph like running a well-organized **office floor**:

```mermaid
flowchart LR
    Folder["State\n(The Case Folder)"]
    Desk1["Node 1\n(Intake Clerk)"]
    Desk2["Node 2\n(Compliance Reviewer)"]
    Arrow["Edges / Command\n(Where to send the folder next)"]
    Save["Checkpointer\n(Photocopy Cabinet)"]

    Folder --> Desk1 --> Arrow --> Desk2
    Desk1 -. saves snapshot .-> Save
    Desk2 -. saves snapshot .-> Save
```

| LangGraph Term | Plain-English Meaning | Why It Exists |
| :--- | :--- | :--- |
| **State** (`TypedDict`) | The **shared case folder** passed from desk to desk. | Every step reads only what's inside and returns a sticky note of *only the fields it changed*. |
| **Input / Output Schema** | The **inbox tray** (what a customer hands in) vs. the **outbox receipt** (what they're allowed to see back). | Keeps internal scratch notes and sensitive raw text from leaking out to callers. |
| **Node** (a Python function) | One **specialized desk** (e.g., `parse_claim`, `run_check`, `approval_gate`). | Small, focused, testable pieces of work. |
| **Edge** (`add_edge`, `add_conditional_edges`) | The **hallway arrows** connecting desks. | Makes flow explicit and drawable as a diagram (`draw_mermaid()`). |
| **Superstep** (Pregel model) | One **synchronized round** on the office floor. All desks triggered in the same round do their work, turn in their sticky notes together, and LangGraph merges them *before* the next round begins. | Explains **why** parallel nodes collide if they overwrite the same field — and why reducers exist. |
| **Reducer** (`Annotated[T, fn]`) | A **merge rule** on a folder tab (e.g., "append new log lines instead of erasing old ones", "keep the highest risk score", "combine flags without duplicates"). | Makes parallel work and multi-step audit trails safe. |
| **`Command(goto=..., update=...)`** | A clerk who **both** writes a sticky note **and** picks the next desk in one atomic move. | Simplifies dynamic routing — as long as you still declare allowed destinations so the map stays accurate. |
| **`Send(node, payload)`** | Printing **N photocopies** of a task and handing them to parallel workers at the same time (e.g., 3 checks for a simple claim, 5 checks for a huge international claim). | Dynamic fan-out when you don't know ahead of time how many workers you need. |
| **Checkpointer** (`SqliteSaver`) | An **automatic filing cabinet on disk** that takes a snapshot after every superstep. | Lets workflows survive restarts, crashes, and multi-day human pauses. |
| **`thread_id`** | The **unique claim folder number** (e.g., `"claim-9042"`). | Keeps Claim A and Claim B completely separate inside the same database. |
| **`interrupt()` & `Command(resume=...)`** | Clicking **"Pause — wait for human"** and later handing back the signed slip. | **Crucial rule:** On resume, LangGraph restarts that node from line 1 to reach the pause point again! So never charge money or send emails *before* `interrupt()`. |
| **Time Travel** (`get_state_history`, `update_state`) | **Rewinding a VCR tape** to before a mistake, editing one note, and pressing Play on a *new branched tape* (leaving the original tape untouched for auditors). | Debug and fix production incidents without re-running expensive upstream steps. |
| **Subgraph** | An **outsourced department** (Settlement) in its own room with its own private paperwork. | Clean boundaries: internal retry counters and rollback stacks don't clutter the main claim folder. |
| **`Runtime` Context** (`context_schema`) | The **office rulebook and live phone lines** (DB clients, API helpers, tenant payout limits) handed to clerks *outside* the folder. | Live clients and secrets should never be photocopied into the saved database checkpoints. |
| **`BaseStore`** | The **company-wide long-term filing cabinet** shared across *different* claim folders. | Remember a vendor who committed fraud last month — while keeping Tenant A's drawer locked away from Tenant B. |
| **`RetryPolicy` & `CachePolicy`** | Rules telling a desk: *"retry if the network blips"* or *"reuse yesterday's answer for 60 seconds."* | Saves time and survives flakiness — **dangerous** if put on a payment desk that isn't duplicate-safe! |

---

## 4. What Each Module (`v0` → `v7`) Adds — and Why It Matters

You will **not** build 8 unrelated toy scripts. You will evolve **one single codebase (`app/`)** through 8 real architectural upgrades:

| Version | Plain-English Upgrade | Real-World Analogy | What Breaks If You Skip This? | LLM Mode |
| :--- | :--- | :--- | :--- | :--- |
| **`v0`** | **2-desk intake line** (`parse_claim` → `draft_decision`) with separate inbox/outbox schemas. | Mailroom opens a messy envelope, fills a form, stamps "Pending Review", hands back a clean receipt. | Internal secrets/raw text leak into outputs; mutating data without returning it gets silently dropped. | **Live Gemini** (`gemini-3.8-flash`) |
| **`v1`** | **Reducers & unerasable audit ledger** (`audit_log`, unique sorted `flags`, monotonic `risk_score`). | Switching from a whiteboard (where the next clerk erases the last note) to a stapled audit log. | Warning flags disappear, audit entries get overwritten, risk scores accidentally drop from `0.9` back to `0.1`. | Offline deterministic |
| **`v2`** | **Routing, bounded review loop & `Command`** (fast-track / reject / writer ↔ critic loop). | Small claims skip the queue; sketchy ones bounce out; borderline ones cycle between writer and reviewer (max N rounds!). | AI drafts stay sloppy, **or** the writer and reviewer argue in an infinite loop burning API money forever. | **Live Gemini** (`gemini-3.8-flash`) |
| **`v3`** | **Parallel dynamic fan-out (`Send`)** + `defer=True` aggregator. | Instead of one clerk doing 5 checks sequentially, 5 specialists check simultaneously and drop results into one inbox tray. | Slow workflows, brittle hard-coded check counts, or concurrent-write crashes (`InvalidUpdateError`). | Offline deterministic |
| **`v4`** | **Disk persistence (`SqliteSaver`) & multi-approver `interrupt()`**. | Putting the folder in a fireproof cabinet while waiting for the Finance VP *and* Compliance Officer to sign off across server restarts. | Restarts wipe pending approvals, shared IDs mix two people's claims, or bad code **double-executes** actions on resume. | Offline deterministic |
| **`v5`** | **Time-travel debugging & branching forks**. | Rewinding Claim #402 to right before a bad score, branching off a corrected timeline, and keeping the old bad timeline untouched as evidence. | You have to replay everything from scratch or manually edit database rows when something goes wrong. | Offline deterministic |
| **`v6`** | **Nested Settlement subgraph + Saga rollback (`Command.PARENT`)**. | Outsourcing money movement to a sealed room that undoes step 1 if step 2 fails, and rings the parent desk if a human must step in. | Main state bloats with internal plumbing, nested pauses break, audit logs get double-counted, partial failures leave money stuck. | Offline deterministic |
| **`v7`** | **Production hardening** (`Runtime` context, `BaseStore`, `RetryPolicy`, `CachePolicy`, `idempotency_key`, `RemainingSteps`, live executive memo). | Adding tenant-locked filing cabinets, duplicate-payment protection, safe retries, answer caching, step-budget guardrails, and an executive summary writer. | Double wire payments on retry, Tenant A seeing Tenant B's fraud notes, database serialization crashes, runaway step loops. | **Live Gemini** (`gemini-3.8-flash`) |

---

## 5. Why Every Module Has a `pr_audit/` Folder

Today, AI tools can generate a 150-line LangGraph workflow in 5 seconds. The hard skill is no longer typing boilerplate — it is **thinking clearly about architecture and catching subtle bugs in code that *looks* completely fine**.

That is why every module gives you **two** jobs:
1. **Build (`app/` + `test_vN.py`):** Refactor ClaimFlow Desk yourself until the contract tests turn green.
2. **Audit (`pr_audit/`):** Put on your Senior Reviewer hat. Open `REVIEW_PROMPT.md` and `buggy_graph.py`, try to **spot the 3 planted bugs with your eyes first**, *then* run `test_audit.py` to see if you caught them all, fix them, and compare your reasoning against `AUDIT_NOTES.md`.

If you complete all 8 modules, you will recognize the exact failure patterns that bite real production teams (and trip up AI code generators constantly).

---

## 6. How to Work Through This Track (Step-by-Step)

1. **Always start by reading the module's `SPEC.md`** — try answering the 2–3 short design questions in your head or on paper before coding.
2. **Edit `langgraph-architecture-track/app/`** — right now it contains a clean starter skeleton for `v0`. It is *supposed* to fail tests at first!
3. **Run the module's `pytest` command** — watch red tests turn green as you build each piece:
   - Offline modules (`v1`, `v3`, `v4`, `v5`, `v6`) run in ~1–2 seconds and cost **$0**.
   - Live Gemini modules (`v0`, `v2`, `v7`) actually call `gemini-3.8-flash` inside `pytest` (using your `GEMINI_API_KEY` from the repo root `.env`).
4. **Do the `pr_audit/` checkpoint** — read `REVIEW_PROMPT.md` + `buggy_graph.py` *before* running `test_audit.py`. Don't peek at `AUDIT_NOTES.md` until you've tried!
5. **Compare against `solutions/vN/`** — only after you've given it a real try (or finished green), compare how your architecture matches the clean reference version.
6. **Keep `REVIEW_CHECKLIST.md` handy** — use it later on *any* personal or work LangGraph project.
7. **When you finish `v7`**, test yourself with **`FINAL_EXAM.md`** (an unseen domain problem + a 6-bug capstone PR with zero hints).

> **Don't panic when tests fail!**
> - `app/` failing `test_v0.py` on day 1 = **expected** (you haven't written `v0` yet!).
> - `pr_audit/buggy_graph.py` failing `test_audit.py` = **expected** (those failures are the bugs you're hunting!).
> - `solutions/vN/` passing `test_vN.py` = your proof that every contract is solvable and cleanly verified.

---

## 7. Quick Glossary (Cheat Sheet)

- **`TypedDict`**: A Python dictionary type with named keys and types (used for `ClaimState`).
- **Partial update**: Returning `{"status": "approved"}` instead of the whole `state` dict — LangGraph merges only that key.
- **Idempotency**: Doing the same operation twice produces the same single real-world effect (e.g., paying invoice `INV-9042` once, never twice).
- **Saga rollback**: A stack of undo steps so if step 2 fails after step 1 succeeded, step 1 is reversed in reverse (LIFO) order.
- **Tenant isolation**: Ensuring Company A can *never* read or overwrite Company B's data.
- **Mermaid diagram (`draw_mermaid()`)**: Text-based flowchart generated directly from your compiled LangGraph so you can visually verify every arrow and branch actually matches your design.
- **Pytest marker `@pytest.mark.live`**: Labels tests that call the real Gemini API. You can skip them anytime with `-m "not live"`.

Ready? Open [README.md](./README.md) for the exact commands, then jump into [modules/00-linear-stategraph/SPEC.md](./modules/00-linear-stategraph/SPEC.md)!
