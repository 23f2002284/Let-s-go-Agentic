import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Load environment variables
load_dotenv()

class ConversationalAgent:
    """An agent that participates in a group chat by reading a shared message history."""
    def __init__(self, name: str, role_description: str):
        self.name = name
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        
        # Give the agent its persona and instructions on how to interact with others
        self.system_prompt = SystemMessage(
            content=f"""You are {self.name}. {role_description}
You are participating in a group chat. 
Read the conversation history and provide your input or critique based on your role.
Keep your responses concise and focused on moving the goal forward.
If you agree that the final result is perfect and ready, end your message with the exact phrase: "I APPROVE"."""
        )

    def generate_reply(self, chat_history: list) -> str:
        """Reads the chat history and generates a response."""
        # Prepend the system prompt to the shared chat history
        messages = [self.system_prompt] + chat_history
        response = self.llm.invoke(messages)
        return response.content

def run_group_chat(topic: str, agents: list[ConversationalAgent], max_rounds: int = 3):
    """Orchestrates a round-robin debate among multiple agents sharing a single state."""
    
    # The shared state (chat history)
    chat_history = [
        HumanMessage(content=f"Moderator: Our goal today is to collaborate and refine the following idea: '{topic}'. Let's begin the discussion.")
    ]
    
    print(f"🎤 [Moderator] Topic: {topic}\n")
    print("=" * 60)
    
    for round_num in range(1, max_rounds + 1):
        print(f"\n--- Round {round_num} ---")
        
        approvals = 0
        
        # Each agent gets a turn to speak in this round
        for agent in agents:
            print(f"\n🗣️  [{agent.name}] is typing...")
            reply_text = agent.generate_reply(chat_history)
            
            print(f"[{agent.name}]: {reply_text}")
            
            # Format the reply so other agents know who said it
            # We use AIMessage to simulate the ongoing conversation block
            chat_history.append(AIMessage(content=f"{agent.name}: {reply_text}"))
            
            # Check for consensus
            if "I APPROVE" in reply_text:
                approvals += 1
                
        # If all agents approve, we have consensus and can end the debate early
        if approvals == len(agents):
            print("\n" + "=" * 60)
            print("✅ [Moderator] Consensus reached! All agents have approved the final idea.")
            break
            
    if approvals < len(agents):
         print("\n" + "=" * 60)
         print("⚠️ [Moderator] Maximum rounds reached without full consensus.")

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 8: The Roundtable (Collaborative Multi-Agent) ===\n")
    
    # 1. Define our agents with conflicting but constructive roles
    creator = ConversationalAgent(
        name="Alice (Creator)",
        role_description="Your job is to generate wild, creative ideas and pitch them to the group. Defend your ideas if criticized, but be willing to compromise."
    )
    
    critic = ConversationalAgent(
        name="Bob (Critic)",
        role_description="Your job is to find the flaws in Alice's ideas. Point out logical fallacies, budget constraints, or safety issues. Do not be mean, just highly analytical."
    )
    
    verifier = ConversationalAgent(
        name="Charlie (Verifier)",
        role_description="Your job is to mediate between Alice and Bob. Take Alice's ideas and Bob's critiques and propose a realistic compromise. You are looking for consensus."
    )
    
    # The order of the agents dictates who speaks when in the round-robin
    debate_team = [creator, critic, verifier]
    
    topic = "Design a new form of public transportation for a city entirely underwater."
    
    # Start the debate!
    run_group_chat(topic=topic, agents=debate_team, max_rounds=3)

if __name__ == "__main__":
    main()
