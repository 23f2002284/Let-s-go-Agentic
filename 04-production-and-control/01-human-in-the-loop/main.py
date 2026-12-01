import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

# Load environment variables
load_dotenv()

# --- Tools ---

@tool
def check_server_status(server_id: str) -> str:
    """Safe tool. Checks if a server is online."""
    # Mock data
    servers = {"srv-01": "Online", "srv-02": "Offline", "db-main": "Online"}
    status = servers.get(server_id, "Unknown Server")
    return f"Status of {server_id}: {status}"

@tool
def reboot_server(server_id: str) -> str:
    """SENSITIVE TOOL. Reboots a production server. This causes downtime!"""
    # This tool requires human approval in our execution loop
    return f"SUCCESS: {server_id} has been forcefully rebooted."

# --- Human-in-the-Loop Execution Loop ---

def run_secure_agent(user_query: str):
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    tools = [check_server_status, reboot_server]
    llm_with_tools = llm.bind_tools(tools)
    
    system_prompt = SystemMessage(
        content="""You are a DevOps assistant. 
You can check server status and reboot servers if requested.
Be helpful and concise."""
    )
    
    messages = [system_prompt, HumanMessage(content=user_query)]
    
    print("\n" + "="*50)
    print(f"👤 User Request: {user_query}")
    print("="*50)
    
    # 1. First LLM Call
    print("🤖 [Agent] Thinking...")
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)
    
    if not ai_msg.tool_calls:
        print(f"🤖 [Agent] Response: {ai_msg.content}")
        return

    # 2. Process Tool Calls with HITL (Human-in-the-Loop) Check
    for tool_call in ai_msg.tool_calls:
        tool_name = tool_call['name']
        tool_args = tool_call['args']
        
        print(f"\n⚠️  [Agent] Wants to execute: {tool_name}({tool_args})")
        
        # Guardrail: Check if the tool is considered sensitive
        if tool_name == "reboot_server":
            print(f"🚨 WARNING: '{tool_name}' is a destructive action!")
            
            # Request explicit human approval
            user_input = input("🛑 Do you approve this action? (y/n): ").strip().lower()
            
            if user_input != 'y':
                print("🚫 [System] Action denied by human operator.")
                # We feed the denial back to the LLM so it knows what happened
                observation = "ERROR: Human operator denied permission to execute this tool."
                messages.append(ToolMessage(content=observation, tool_call_id=tool_call['id']))
                continue # Skip execution
            else:
                print("✅ [System] Action approved. Proceeding...")
                
        # Execute the tool (either it was safe, or it got approved)
        print(f"⚙️  [System] Executing {tool_name}...")
        
        if tool_name == "check_server_status":
            observation = check_server_status.invoke(tool_args)
        elif tool_name == "reboot_server":
            observation = reboot_server.invoke(tool_args)
        else:
            observation = "Unknown tool."
            
        print(f"🔍 [Observation]: {observation}")
        
        # Append observation to history
        messages.append(ToolMessage(
            content=str(observation),
            tool_call_id=tool_call['id']
        ))

    # 3. Final LLM Call to summarize the outcome
    print("\n🤖 [Agent] Generating final response based on observations...")
    final_response = llm_with_tools.invoke(messages)
    print(f"\n🤖 [Agent] Final Answer: {final_response.content}")

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 9: The Guardian (Human-in-the-Loop) ===")
    
    # Scenario 1: A safe action (no approval needed)
    print("\n--- Scenario 1: Safe Action ---")
    run_secure_agent("Can you check the status of srv-01?")
    
    # Scenario 2: A destructive action (requires approval - try saying 'n' first!)
    print("\n--- Scenario 2: Destructive Action ---")
    run_secure_agent("Oh no, srv-02 is acting up! Reboot it immediately!")

if __name__ == "__main__":
    main()
