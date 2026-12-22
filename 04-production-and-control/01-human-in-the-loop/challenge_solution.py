import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

_ROOT = str(Path(__file__).resolve().parents[2])
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from utils.response_utils import fetch_response_text  # noqa: E402

load_dotenv()

AUDIT_FILE = Path(__file__).resolve().parent / "hitl_audit.jsonl"

# --- 1. Tools ---


@tool
def check_server_status(server_id: str) -> str:
    """READ tool. Safe — checks whether a server is online."""
    servers = {"srv-01": "Online", "srv-02": "Offline", "db-main": "Online"}
    status = servers.get(server_id, "Unknown Server")
    return f"Status of {server_id}: {status}"


@tool
def scale_replicas(service: str, count: int) -> str:
    """WRITE tool. Scales a service to the requested replica count."""
    return f"SUCCESS: Scaled '{service}' to {count} replicas."


@tool
def reboot_server(server_id: str) -> str:
    """DESTRUCTIVE tool. Reboots a production server (causes downtime)."""
    return f"SUCCESS: {server_id} has been forcefully rebooted."


# Lookup table so we never need a growing if/elif chain to invoke tools.
TOOLS = {
    "check_server_status": check_server_status,
    "scale_replicas": scale_replicas,
    "reboot_server": reboot_server,
}

# --- 2. Risk-Tier Policy ---
# READ        -> auto-execute silently
# WRITE       -> auto-execute with warning if count <= 5; ask approval if count > 5
# DESTRUCTIVE -> always ask approval; allow operator to type 'edit' to change server_id
TOOL_RISK_POLICY = {
    "check_server_status": "READ",
    "scale_replicas": "WRITE",
    "reboot_server": "DESTRUCTIVE",
}

# --- 3. Append-Only JSONL Audit Logger ---


def log_audit(tool_name: str, args: dict, risk_tier: str, decision: str) -> None:
    """Append one JSON record per tool decision to hitl_audit.jsonl."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool_name": tool_name,
        "args": args,
        "risk_tier": risk_tier,
        "decision": decision,
    }
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


# --- 4. Guardrail Check (Easy to Read & Test) ---


def evaluate_hitl_policy(tool_name: str, tool_args: dict) -> tuple[str, dict, str]:
    """
    Decide whether a tool call should run, be edited, or be blocked.
    Returns: (decision, final_args, risk_tier)
    """
    final_args = dict(tool_args)
    # Fail-safe default: any unknown/unlisted tool is treated as DESTRUCTIVE.
    risk_tier = TOOL_RISK_POLICY.get(tool_name, "DESTRUCTIVE")

    if tool_name not in TOOLS:
        return "blocked_unknown_tool", final_args, risk_tier

    if risk_tier == "READ":
        print(f"🟢 [READ] '{tool_name}' is safe — auto-executing.")
        return "auto_approved", final_args, risk_tier

    if risk_tier == "WRITE":
        count = int(final_args.get("count", 0))
        if count <= 5:
            print(f"🟡 [WRITE WARNING] '{tool_name}' count={count} (<= 5) — auto-running with warning.")
            return "auto_approved_warning", final_args, risk_tier

        print(f"🟡 [WRITE APPROVAL] '{tool_name}' wants count={count} (> 5)!")
        choice = input("🛑 Approve this scaling change? (y/n): ").strip().lower()
        return ("approved" if choice == "y" else "denied"), final_args, risk_tier

    # DESTRUCTIVE tier
    print(f"🚨 [DESTRUCTIVE] '{tool_name}' causes downtime! Args: {final_args}")
    choice = input("🛑 Approve, deny, or edit server_id? (y/n/edit): ").strip().lower()
    if choice == "y":
        return "approved", final_args, risk_tier
    if choice == "edit":
        new_server_id = input(f"✏️  Enter new server_id (currently '{final_args.get('server_id', '')}'): ").strip()
        if not new_server_id:
            print("🚫 [System] Blank server_id entered — treating as denied.")
            return "denied", final_args, risk_tier
        final_args["server_id"] = new_server_id
        print(f"✏️  [System] Updated server_id to '{new_server_id}'. Proceeding...")
        return "edited", final_args, risk_tier
    return "denied", final_args, risk_tier


# --- 5. Agent Execution Loop ---


def run_secure_agent(user_query: str) -> None:
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    llm_with_tools = llm.bind_tools(list(TOOLS.values()))

    system_prompt = SystemMessage(
        content=(
            "You are a DevOps assistant. You can check server status, "
            "scale service replicas, and reboot servers when requested. "
            "Be helpful and concise."
        )
    )
    messages = [system_prompt, HumanMessage(content=user_query)]

    print("\n" + "=" * 55)
    print(f"👤 User Request: {user_query}")
    print("=" * 55)

    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    if not ai_msg.tool_calls:
        print(f"🤖 [Agent] Response: {fetch_response_text(ai_msg)}")
        return

    for tool_call in ai_msg.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        print(f"\n⚠️  [Agent] Wants to call: {tool_name}({tool_args})")

        decision, final_args, risk_tier = evaluate_hitl_policy(tool_name, tool_args)
        log_audit(tool_name, final_args, risk_tier, decision)

        if decision in ("denied", "blocked_unknown_tool"):
            msg = (
                f"ERROR: Human operator denied '{tool_name}'."
                if decision == "denied"
                else f"ERROR: Unknown tool '{tool_name}' blocked by policy."
            )
            print(f"🚫 [System] {msg}")
            messages.append(ToolMessage(content=msg, tool_call_id=tool_call["id"]))
            continue

        print(f"⚙️  [System] Executing {tool_name}({final_args})...")
        observation = TOOLS[tool_name].invoke(final_args)
        if decision == "edited":
            observation = f"{observation} (Operator edited args to {final_args})"

        print(f"🔍 [Observation]: {observation}")
        messages.append(ToolMessage(content=str(observation), tool_call_id=tool_call["id"]))

    final_response = llm_with_tools.invoke(messages)
    print(f"\n🤖 [Agent] Final Answer: {fetch_response_text(final_response)}")


def main() -> None:
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Challenge 04-01: Risk-Tiered HITL + JSONL Audit Log ===")
    print(f"Audit log path: {AUDIT_FILE}")

    # 1. READ -> auto-executes silently
    run_secure_agent("Can you check the status of srv-01?")

    # 2. WRITE (count <= 5) -> auto-executes with warning
    run_secure_agent("Scale auth-api to 3 replicas.")

    # 3. WRITE (count > 5) -> asks y/n approval
    run_secure_agent("Scale auth-api to 10 replicas.")

    # 4. DESTRUCTIVE -> asks y/n/edit (try typing 'edit' and entering 'srv-02'!)
    run_secure_agent("srv-01 is acting up — reboot it immediately!")

    print(f"\nDone! Inspect all logged decisions in: {AUDIT_FILE}")


if __name__ == "__main__":
    main()
