# Lesson 18-02 · Playwright Browser Automation Loop (DOM + Screenshot → Act → Verify)

> **Domain:** E2E Web QA · **Concepts:** Playwright Headless Chromium, Compact Interactive DOM + Vision Screenshot Observation, `StateGraph` Observe-Act-Verify Loop, Multimodal Post-Action Assertion

Demonstrates a **multimodal browser QA agent** driving a real local web app (`CloudOps Incident Portal`) via Playwright Chromium. At every step, the agent observes **both** a compact interactive DOM tree (exact CSS selectors + options) and a live PNG screenshot, chooses one structured `BrowserAction` (`select`, `fill`, `click`, `done`), executes it, and ends with a Vision-based `QAVerdict` verifying the rendered confirmation banner.

## Files

- `main.py` — Spins up a local HTTP server (`127.0.0.1:0`) serving an interactive CloudOps Incident Portal, launches headless Playwright Chromium (`145.x`), and runs a `StateGraph` (`observe_page` → `decide_action` → `act` → `verify_screenshot`) to file and visually verify an incident ticket.
- `CHALLENGE.md` — Unsolved follow-up challenge for multi-step local form automation with validation errors & visual assertions.

## How to Run

```bash
python 18-multimodal-and-serving/02-browser-automation-loop/main.py
```

*(Requires `playwright install chromium` if Chromium is not already installed.)*

## Senior Engineer Contract

1. **Job Contract:** Drive a multi-input browser form (`<select>`, `<input>`, `<button>`) in a Playwright Observe-Act-Verify loop using DOM + screenshot grounding, then confirm success visually from the final screenshot.
2. **What Can Go Wrong:**
   - **Sending raw 50KB HTML to the LLM:** Raw DOM markup bloats tokens and hides interactive controls; extract only interactive elements (`id`, `tag`, `type`, `options`, `value`) and pair with a screenshot.
   - **Blind pixel coordinates without DOM selectors:** Clicking by `(x, y)` breaks across viewport sizes; grounding on Playwright CSS selectors (`#service-select`, `#assignee-input`) + visual state verification gets the best of both worlds.
   - **Unbounded browser loops:** Always enforce `max_steps` in `BrowserState` so a stuck button doesn't spin forever.
3. **Success Criteria:**
   - Agent selects `payments-gw` and `SEV-1`, fills `sre-lead@acme.io`, clicks `#create-ticket-btn`, and `verify_screenshot` confirms `passed=True` with `INC-9042` visible in the green confirmation banner.

## What We Learned (Observed From Live Run)

- **Compact interactive DOM + Vision beats raw HTML:** Extracting only visible `select`/`input`/`button`/`#ticket-banner` controls paired with a PNG screenshot drove a clean 4-action execution (`select -> select -> fill -> click`) followed by `done` and `QAVerdict(passed=True, observed_ticket_id='INC-9042', banner_color='green')`.
- **Self-contained local server + headless Chromium:** Serving HTML on `127.0.0.1:0` in a daemon thread makes Playwright E2E loops completely reproducible offline with zero external flakiness.
- Multi-step wizard & validation-error recovery challenge saved in [CHALLENGE.md](CHALLENGE.md).
