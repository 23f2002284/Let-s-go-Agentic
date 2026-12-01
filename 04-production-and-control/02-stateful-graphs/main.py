import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv

# LangGraph imports
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

# 1. Define the State
# In LangGraph, the 'State' is a dictionary that is passed between nodes.
# `add_messages` tells the graph to append new messages to the existing list, rather than overwrite it.
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# 2. Define the Nodes
def call_model(state: AgentState):
    """This node simply calls the LLM with the current state's messages."""
    print("🤖 [Node: call_model] Generating response...")
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    
    # We prepend a system prompt on the fly
    system_prompt = SystemMessage(
        content="You are a helpful assistant with a perfect memory of this conversation."
    )
    
    messages = [system_prompt] + state["messages"]
    response = llm.invoke(messages)
    
    # Returning a dictionary updates the state. 
    # Because of `add_messages`, this appends the AI's response to the list.
    return {"messages": [response]}

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 10: The Time Traveler (LangGraph & Checkpointing) ===\n")
    
    # 3. Build the Graph
    workflow = StateGraph(AgentState)
    
    # Add our single node
    workflow.add_node("agent", call_model)
    
    # Define the edges (how data flows)
    workflow.add_edge(START, "agent")
    workflow.add_edge("agent", END)
    
    # 4. Add the Checkpointer (Memory / Time Travel)
    # MemorySaver saves the graph state at every step in memory.
    # In production, you would use a database saver (like PostgresSaver or RedisSaver).
    checkpointer = MemorySaver()
    
    # Compile the graph
    app = workflow.compile(checkpointer=checkpointer)
    
    # 5. Execute the Graph with a Thread ID
    # The thread ID is crucial. It tells the checkpointer WHICH conversation to load/save.
    config = {"configurable": {"thread_id": "user_session_123"}}
    
    # --- Interaction 1 ---
    print("\n--- User Turn 1 ---")
    user_input_1 = "Hi, my name is Captain Picard."
    print(f"User: {user_input_1}")
    
    # Stream the output from the graph
    for event in app.stream({"messages": [HumanMessage(content=user_input_1)]}, config):
        for value in event.values():
            print(f"AI: {value['messages'][-1].content}")
            
    # --- Interaction 2 (State Persistence) ---
    print("\n--- User Turn 2 ---")
    user_input_2 = "What is my name?"
    print(f"User: {user_input_2}")
    
    # We call the graph again with the SAME thread_id. 
    # The Checkpointer automatically loads the previous state before running!
    for event in app.stream({"messages": [HumanMessage(content=user_input_2)]}, config):
        for value in event.values():
            print(f"AI: {value['messages'][-1].content}")
            
    # --- Bonus: The Time Machine! ---
    print("\n--- 🕰️ Time Travel Demonstration ---")
    print("Let's look at the history of states saved for this thread.")
    
    # We can fetch all saved states (checkpoints) for this thread
    state_history = list(app.get_state_history(config))
    print(f"Found {len(state_history)} saved states.")
    
    # If we want, we could branch off from an old state by passing an older config!
    print("Because the state is checkpointed, if this script crashed, we could resume from the exact last node without losing data!")

if __name__ == "__main__":
    main()
