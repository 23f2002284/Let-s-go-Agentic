# CS329Z Reconstructed Lectures: L14 (Andrew Ng Fireside Chat) & L16 (SWE-bench Guest Lecture)

> **Why This File Exists:** Lectures `14` and `16` on [cs329z.stanford.edu](https://cs329z.stanford.edu/) were fireside / guest-lecture discussions without slide PDFs. This file reconstructs their full technical structure, timestamps, and engineering lessons directly from [L14.md](../transcripts/L14.md) and [L16.md](../transcripts/L16.md).

---

## L14 · Mon, Nov 9 — Fireside Chat with Andrew Ng (Hosted by Diyi Yang)

- **Video:** https://youtu.be/aDHf1r6ZZRA | **Transcript:** [transcripts/L14.md](../transcripts/L14.md) (`1,521` snippets)
- **Main Themes & Engineering Takeaways:**
  1. **`[00:05–13:20]` Empirical Iteration Beats Armchair Theorizing:** Real external APIs often enforce undocumented rate limits well below published thresholds. Rather than over-theorizing upfront, build a quick agent harness on realistic cases, watch concrete failure modes, and tighten systematically.
  2. **`[16:57–26:15]` Verifiable vs. Judgment Tasks:** SFT and RL excel on **verifiable tasks** with crisp pass/fail signals (unit-tested code, exact answers). Yet much valuable enterprise work consists of **judgment tasks** (many valid outputs, nuanced tradeoffs) where human judgment, taste, and problem definition remain critical.
  3. **`[28:17–42:20]` Production Reliability, Trust & Human Code Review:** Andrew warns directly about real-world coding-agent disasters — **permanent data deletion** and **production security vulnerabilities**. Until formal verification or probabilistic safety bounds reach ~99.8%+ confidence, teams still need rigorous review gates, while recognizing agents tend to write overly verbose boilerplate (e.g., excessive CSS on empty pages).
  4. **`[44:13–56:33]` Academia vs. Frontier Labs & Vertical Deployment:** While frontier pretraining requires massive compute, academic/applied teams hold distinct advantages in **long-horizon interaction safety**, evaluation design, and domain-specific integration across healthcare, manufacturing, and education—where organizational change takes a decade rather than happening overnight.
  5. **`[01:01:59–01:10:44]` Future of Coding & 1-on-1 AI Education:** Hand-written code share will shrink toward compiler-like abstraction levels as correctness-grounded feedback loops improve, while AI chatbots alone fail learners (*"like trying to learn math by doomscrolling social media"*), motivating structured 1-to-1 mastery workflows.

---

## L16 · Mon, Nov 16 — Guest Lecture: `SWE-bench` (Carlos Jimenez & Alexander Wettig, Anthropic)

- **Video:** https://youtu.be/heiGKFgvJvk | **Transcript:** [transcripts/L16.md](../transcripts/L16.md) (`1,624` snippets) | **Primary Paper:** [`arxiv:2310.06770`](https://arxiv.org/abs/2310.06770)
- **Main Themes & Engineering Takeaways:**
  1. **`[00:05–15:40]` Origin of `SWE-bench` & Why `2%` > `0%`:** Real-world GitHub issues + PR test patches naturally pair open-ended problem statements with deterministic execution verifiers. Seeing an initial `~2%` solve rate signaled structure models could learn, whereas `0%` usually indicates harness or evaluation bugs.
  2. **`[15:42–25:35]` Environment Construction Is the Hardest Part:** Collecting tasks is easy; **reproducibly containerizing historical Python repos** (pinned transitive dependencies, build scripts, PR test-patch splitting across hundreds of commits — e.g., why `huggingface/transformers` or NumPy required heavy environment engineering, handled largely by John Yang & team) determines whether evaluation data actually works.
  3. **`[25:38–38:50]` Look at Your Raw Data & Verification Limits:** Like `MMLU`, noisy PR descriptions or brittle unit tests distort signal unless benchmark authors inspect failing trajectories directly (directly relevant to CS329Z **HW2**).
  4. **`[38:53–52:40]` Benchmark → Harness (`SWE-agent`) → Training Sequence:** Initial `SWE-bench` baselines used simple **RAG over files** just to probe raw model reasoning before `SWE-agent` introduced a tailored **Agent-Computer Interface (ACI)** (file windowing, edit feedback, test loops). Only *after* strong evaluation + harness baselines did training models specifically for software engineering pay off cleanly.
  5. **`[52:42–01:13:44]` Beyond Deterministic Unit Tests:** GitHub PRs leverage existing human engineering labor for verification, whereas open-ended qualitative workflows lack clean deterministic checks — pushing research toward rubric-based evaluators and capability-targeted evaluations with clear headroom.
