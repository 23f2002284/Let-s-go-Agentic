import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Load environment variables
load_dotenv()

class SlidingWindowMemoryAgent:
    """
    An agent that implements a 'Sliding Context Window' memory.
    It truncates conversation history to save tokens and prevent context overflow.
    """
    def __init__(self, max_messages: int = 4):
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        self.system_prompt = SystemMessage(
            content="You are a helpful assistant. You chat with users but you have a limited memory capacity."
        )
        self.memory = []
        self.max_messages = max_messages

    def add_to_memory(self, message):
        """Adds a message to memory and truncates if necessary (sliding window)."""
        self.memory.append(message)
        
        # If memory exceeds the limit, keep only the most recent N messages
        if len(self.memory) > self.max_messages:
            self.memory = self.memory[-self.max_messages:]

    def chat(self, user_input: str) -> str:
        # 1. Add user's new message to memory
        user_msg = HumanMessage(content=user_input)
        self.add_to_memory(user_msg)
        
        # 2. Construct the full payload: System Prompt + Truncated Memory
        full_context = [self.system_prompt] + self.memory
        
        # 3. Call the LLM
        ai_response = self.llm.invoke(full_context)
        
        # 4. Add the AI's response back to memory
        self.add_to_memory(ai_response)
        
        return ai_response.content

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 3: The Elephant's Brain (Memory & State) ===")
    print("Agent configured with a Sliding Window Memory (Max 4 messages).\n")
    
    # 4 messages = 2 interactions (Human -> AI -> Human -> AI)
    agent = SlidingWindowMemoryAgent(max_messages=4)
    
    # Simulate an ongoing conversation
    prompts = [
        "Hi! My name is Alice, and my favorite color is blue.",
        "I have a pet dog named Max. He's a golden retriever.",
        "What is my favorite color?",   # The agent should remember this (it's recent)
        "What is my pet's name?",      # The agent should remember this
        "By the way, do you remember my name?" # The agent will FORGET this (Alice is pushed out of the 4-message window!)
    ]
    
    for i, prompt in enumerate(prompts):
        print(f"User: {prompt}")
        response = agent.chat(prompt)
        print(f"AI:   {response}")
        
        # Show what is currently in the agent's short-term memory
        print(f"\n[Debug] Memory currently holds {len(agent.memory)} messages.")
        print("-" * 50)

if __name__ == "__main__":
    main()
