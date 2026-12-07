from __future__ import annotations

import base64
import functools
import http.server
import os
import threading
from pathlib import Path
from typing import Any, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from playwright.sync_api import Page, sync_playwright
from pydantic import BaseModel, Field

load_dotenv()

CHAT_MODEL = "gemini-2.5-flash"
LESSON_DIR = Path(__file__).resolve().parent
SCREENSHOTS_DIR = LESSON_DIR / "screenshots"

PORTAL_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>CloudOps Incident Portal</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f4f6fa; margin: 40px; color: #1e293b; }
    .card { max-width: 520px; background: #fff; padding: 24px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,.08); }
    label { display: block; margin-top: 14px; font-weight: 600; }
    select, input { width: 100%; padding: 8px 10px; margin-top: 6px; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
    button { margin-top: 18px; width: 100%; padding: 10px; background: #2563eb; color: #fff; font-weight: 600; border: 0; border-radius: 6px; cursor: pointer; }
    #ticket-banner { display: none; margin-top: 18px; padding: 12px 14px; background: #dcfce7; border: 1px solid #16a34a; color: #14532d; border-radius: 6px; font-weight: 600; }
  </style>
</head>
<body>
  <div class="card">
    <h2>CloudOps Incident Portal</h2>
    <label for="service-select">Target Service</label>
    <select id="service-select">
      <option value="auth-api">auth-api</option>
      <option value="checkout-api">checkout-api</option>
      <option value="payments-gw">payments-gw</option>
    </select>

    <label for="severity-select">Severity</label>
    <select id="severity-select">
      <option value="SEV-3">SEV-3</option>
      <option value="SEV-2">SEV-2</option>
      <option value="SEV-1">SEV-1</option>
    </select>

    <label for="assignee-input">On-Call Assignee Email</label>
    <input id="assignee-input" type="email" placeholder="oncall@acme.io" />

    <button id="create-ticket-btn" onclick="submitTicket()">Create Incident Ticket</button>
    <div id="ticket-banner"></div>
  </div>
  <script>
    function submitTicket() {
      const svc = document.getElementById('service-select').value;
      const sev = document.getElementById('severity-select').value;
      const email = document.getElementById('assignee-input').value.trim();
      const banner = document.getElementById('ticket-banner');
      if (!email) {
        banner.style.display = 'block';
        banner.style.background = '#fee2e2';
        banner.style.borderColor = '#dc2626';
        banner.style.color = '#7f1d1d';
        banner.textContent = 'ERROR: Assignee email is required.';
        return;
      }
      banner.style.display = 'block';
      banner.style.background = '#dcfce7';
      banner.style.borderColor = '#16a34a';
      banner.style.color = '#14532d';
      banner.textContent = `Ticket INC-9042 created for ${svc} [${sev}] -> ${email}`;
    }
  </script>
</body>
</html>
"""


class QuietHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = PORTAL_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def start_local_portal() -> tuple[http.server.ThreadingHTTPServer, str]:
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/"


class BrowserAction(BaseModel):
    """Single atomic Playwright action chosen from DOM + Screenshot observation."""

    action: Literal["select", "fill", "click", "done"]
    selector: str = Field(default="", description="CSS selector like '#service-select' or '#create-ticket-btn'.")
    value: str = Field(default="", description="Value to select or fill (empty for click/done).")
    reasoning: str = Field(description="Brief reason why this is the next step toward the goal.")


class QAVerdict(BaseModel):
    """Final visual QA assertion extracted from the post-action screenshot."""

    passed: bool
    observed_ticket_id: str
    banner_color: Literal["green", "red", "none"]
    summary: str


class BrowserState(TypedDict):
    goal: str
    step: int
    max_steps: int
    dom_snapshot: str
    screenshot_b64: str
    last_action: dict[str, Any]
    history: list[str]
    verdict: dict[str, Any]


def capture_dom_and_screenshot(page: Page) -> tuple[str, str]:
    """Extract compact interactive DOM state + base64 PNG screenshot."""
    dom_summary = page.evaluate(
        """() => {
            const controls = [];
            document.querySelectorAll('select, input, button, #ticket-banner').forEach(el => {
                const style = window.getComputedStyle(el);
                if (style.display === 'none') return;
                const item = { tag: el.tagName.toLowerCase(), id: '#' + el.id };
                if (el.tagName === 'SELECT') {
                    item.value = el.value;
                    item.options = Array.from(el.options).map(o => o.value);
                } else if (el.tagName === 'INPUT') {
                    item.value = el.value;
                    item.placeholder = el.placeholder;
                } else {
                    item.text = el.textContent.trim();
                }
                controls.push(item);
            });
            return JSON.stringify(controls, null, 2);
        }"""
    )
    png_bytes = page.screenshot(full_page=True)
    return dom_summary, base64.b64encode(png_bytes).decode("utf-8")


def observe_node(state: BrowserState, *, page: Page) -> dict:
    """Node 1: Observe interactive DOM + live screenshot."""
    dom_snapshot, screenshot_b64 = capture_dom_and_screenshot(page)
    return {"dom_snapshot": dom_snapshot, "screenshot_b64": screenshot_b64}


def decide_node(state: BrowserState) -> dict:
    """Node 2: Decide the next BrowserAction from DOM + Screenshot."""
    if state["step"] >= state["max_steps"]:
        return {
            "last_action": {
                "action": "done",
                "selector": "",
                "value": "",
                "reasoning": "Reached max_steps safety cap.",
            }
        }

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(BrowserAction)
    action = llm.invoke(
        [
            SystemMessage(
                content=(
                    "You are a Playwright Browser QA agent. Inspect the interactive DOM JSON AND "
                    "the current screenshot. Issue ONE next action (`select`, `fill`, `click`, or `done`). "
                    "Only choose `done` AFTER you visibly see the green confirmation banner with a ticket ID."
                )
            ),
            HumanMessage(
                content=[
                    {
                        "type": "text",
                        "text": (
                            f"Goal: {state['goal']}\n"
                            f"Completed actions so far: {state['history']}\n"
                            f"Visible interactive DOM:\n{state['dom_snapshot']}"
                        ),
                    },
                    {
                        "type": "image",
                        "base64": state["screenshot_b64"],
                        "mime_type": "image/png",
                    },
                ]
            ),
        ]
    )
    print(f"  [Step {state['step'] + 1} | Decide] {action.action}({action.selector!r}, {action.value!r}) — {action.reasoning}")
    return {"last_action": action.model_dump()}


def act_node(state: BrowserState, *, page: Page) -> dict:
    """Node 3: Execute the Playwright action and record history."""
    act = state["last_action"]
    kind = act["action"]
    sel = act["selector"]
    val = act["value"]

    if kind == "select":
        page.select_option(sel, val)
    elif kind == "fill":
        page.fill(sel, val)
    elif kind == "click":
        page.click(sel)

    history = [*state["history"], f"{kind}({sel}, {val})"]
    return {"step": state["step"] + 1, "history": history}


def route_after_decide(state: BrowserState) -> Literal["act", "verify"]:
    return "verify" if state["last_action"]["action"] == "done" else "act"


def verify_node(state: BrowserState, *, page: Page) -> dict:
    """Node 4: Capture final screenshot and run Vision QAVerdict assertion."""
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    final_path = SCREENSHOTS_DIR / "final_qa_screenshot.png"
    png_bytes = page.screenshot(full_page=True)
    final_path.write_bytes(png_bytes)
    b64 = base64.b64encode(png_bytes).decode("utf-8")

    llm = ChatGoogleGenerativeAI(model=CHAT_MODEL).with_structured_output(QAVerdict)
    verdict = llm.invoke(
        [
            SystemMessage(content="You are an E2E Visual QA verifier. Inspect the screenshot against the goal."),
            HumanMessage(
                content=[
                    {"type": "text", "text": f"Verify goal completed cleanly: {state['goal']}"},
                    {"type": "image", "base64": b64, "mime_type": "image/png"},
                ]
            ),
        ]
    )
    print(f"  [Visual Verify] saved={final_path.name} | passed={verdict.passed} | ticket={verdict.observed_ticket_id}")
    return {"verdict": verdict.model_dump()}


def build_browser_graph(page: Page):
    graph = StateGraph(BrowserState)
    graph.add_node("observe", functools.partial(observe_node, page=page))
    graph.add_node("decide", decide_node)
    graph.add_node("act", functools.partial(act_node, page=page))
    graph.add_node("verify", functools.partial(verify_node, page=page))

    graph.add_edge(START, "observe")
    graph.add_edge("observe", "decide")
    graph.add_conditional_edges("decide", route_after_decide, {"act": "act", "verify": "verify"})
    graph.add_edge("act", "observe")
    graph.add_edge("verify", END)
    return graph.compile()


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Lesson 18-02: Playwright Browser Automation Loop (DOM + Screenshot) ===\n")
    server, url = start_local_portal()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 800, "height": 640})
            page.goto(url)

            app = build_browser_graph(page)
            goal = (
                "Create a SEV-1 incident ticket for service 'payments-gw' assigned to "
                "'sre-lead@acme.io' and verify the confirmation banner appears."
            )
            result = app.invoke(
                {
                    "goal": goal,
                    "step": 0,
                    "max_steps": 8,
                    "dom_snapshot": "",
                    "screenshot_b64": "",
                    "last_action": {},
                    "history": [],
                    "verdict": {},
                }
            )
            browser.close()
    finally:
        server.shutdown()

    print(f"\nSteps executed ({result['step']}): {result['history']}")
    print(f"Final QA Verdict: {result['verdict']}")


if __name__ == "__main__":
    main()
