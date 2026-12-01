import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, ToolMessage

# Load environment variables
load_dotenv()

# 1. Define a tool using the @tool decorator
@tool
def get_current_weather(location: str) -> str:
    """Get the current weather in a given location."""
    # This is a mock function. In a real app, you'd call a weather API.
    mock_weather_data = {
        "New York": "Sunny, 22°C",
        "London": "Rainy, 14°C",
        "Tokyo": "Cloudy, 18°C"
    }
    # Return a default string if the location isn't in our mock data
    return mock_weather_data.get(location, "Weather data not available for this location.")

def main():
    # Ensure the API key is present
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 1: The Toolsmith ===")
    print("Setting up LLM and binding tools...\n")
    
    # 2. Setup the LLM
    # We use gemini-2.5-flash as recommended in the project setup
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    
    # Bind the tool to the LLM so it knows the tool exists and its schema
    llm_with_tools = llm.bind_tools([get_current_weather])
    
    user_query = "What is the weather like in Tokyo today?"
    print(f"User: {user_query}")
    
    # Create the conversation history
    messages = [HumanMessage(content=user_query)]
    
    # 3. First LLM Call (The LLM evaluates the prompt and decides if it needs a tool)
    print("\n[LLM is thinking...]")
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)
    
    # Check if the LLM decided to call any tools
    if ai_msg.tool_calls:
        for tool_call in ai_msg.tool_calls:
            print(f"[LLM decided to use a tool]")
            print(f"Tool Name: {tool_call['name']}")
            print(f"Arguments: {tool_call['args']}")
            
            # 4. Execute the tool locally in Python
            print(f"\n[Executing '{tool_call['name']}' locally...]")
            
            # We map the tool call name to the actual Python function
            if tool_call['name'] == "get_current_weather":
                # Execute the tool with the arguments provided by the LLM
                tool_output = get_current_weather.invoke(tool_call['args'])
                print(f"Tool Output: {tool_output}")
                
                # Append the tool's result back into the message history
                messages.append(ToolMessage(
                    content=str(tool_output),
                    tool_call_id=tool_call['id']
                ))
        
        # 5. Second LLM Call (LLM reads the tool output to formulate a final human-readable answer)
        print("\n[LLM is generating final response based on tool output...]")
        final_response = llm_with_tools.invoke(messages)
        print(f"\nFinal AI Response: {final_response.content}")
    else:
        # The LLM answered directly without needing a tool
        print(f"\nFinal AI Response: {ai_msg.content}")

if __name__ == "__main__":
    main()
