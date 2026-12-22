# Digest 05: Proactive Agents, General User Models (`GUM`) & Guest Perspectives (`L10`, `L14`, `L16`, `L19`)

> **Lectures Covered:** `L19` (*Proactive Agents*), plus consolidated takeaways from guest sessions `L10` (*Terminal-Bench*), `L14` (*Andrew Ng Fireside Chat*), and `L16` (*SWE-bench*). See [missing_slides_L14_L16.md](../readings/missing_slides_L14_L16.md) for detailed `L14`/`L16` notes.

---

## L19 · Proactive Agents & General User Models (`GUM`, 59 Slides)
- **Reactive vs. Proactive Shift (*Lu et al. 2024*):** Reactive agents wait passively for prompts; **proactive agents** continuously observe environment streams and decide *whether, when, and how* to act or assist before being asked.
- **Historical Roots (`KLM/GOMS 1983` → `Mixed-Initiative 1999`, Horvitz):**
  1. Value-added automation under uncertainty about user goals.
  2. Modeling user attention cost & interruption timing cleanly via **Expected Utility**: balance `U(act | goal)` vs. `-cost(interrupt | no_goal)`.
- **Three Always-On Reference Designs (`s22`):**
  1. **`OpenClaw`:** Wakes on inbound messages + `30-min` scheduled heartbeat automations (`NO_REPLY` to remain silent cleanly).
  2. **Anthropic Always-On Pattern:** Event inbox + timers + persistent memory + explicit permission tiers + outbox.
  3. **`General User Model (GUM)` (*Shaikh et al., UIST 2025*):** Builds calibrated hypotheses *(preferences, knowledge, goals, habits)* from raw screen/app/calendar observation streams, audits observations through **Contextual Integrity privacy checks**, and exposes confidence scores to downstream proactive tools.
- **Next-Action Prediction & `Coco` Dual-Agent Case Study (`s34–55`):**
  - `NAPsack` (`1,800h`, `1.9M` screenshots, `360K` labeled actions): predicts next user actions under partial predictability (`LongNAP` `+39.4%`).
  - **Dual-Agent Architecture (`Observer Agent` + `Execution Agent`):** Always-on local Observer detects repetition/workflow friction (e.g., running locally via `Qwen3.5-35B-A3B-FP8` at `2.8s` TTFT) while protecting screen/bystander privacy.
- **Four Evaluation Pillars for Proactivity (`s40`):** **Timing** (*when to chime vs stay quiet*), **Boundaries** (*contextual integrity — what never to trigger on*), **Relevance** (*usefulness of suggestions*), and **Local Privacy/Trust** (*bystanders visible in chats/screens*). *(Uncovered `Memory Stream + MemGPT + Proactive GUM` lab → `24-06`!)*

---

## Cross-Cutting Lessons From Course Leadership & Guest Lectures (`L10`, `L14`, `L16`)
- **Build Harness → Observe Empirical Breaks → Formalize Verifier:** Both `SWE-bench` (`L16`), `Terminal-Bench` (`L10`), and Andrew Ng (`L14`) stress the same empirical engineering flywheel: real APIs, flaky test environments, and silent agent deletion bugs only surface when you run actual tasks in isolated sandboxes and inspect raw failing traces directly.
- **Verifiable Tasks vs. Judgment Tasks (`L14`, `L16`):** Unit-tested patches (`SWE-bench`) accelerate RL and automated iteration, whereas open-ended engineering taste and safety-critical judgment require explicit confidence bounds or rigorous human review gates.
