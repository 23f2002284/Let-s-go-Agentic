import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

class RouterAgent:
    """
    An Intent Classifier that routes user queries to the appropriate sub-agent or tool path.
    """
    def __init__(self):
        # We use strict JSON formatting so the LLM output can be parsed consistently
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            model_kwargs={"response_mime_type": "application/json"}
        )
        
        # System prompt dictating the routing logic and allowed destinations
        self.system_prompt = SystemMessage(
            content="""You are a strict Intent Classification Router.
Analyze the user's query and route it to one of the following departments:
1. "customer_support": For refunds, account issues, or complaints.
2. "technical_support": For bugs, errors, login failures, or coding help.
3. "sales": For pricing, purchasing, or enterprise quotes.
4. "general": For anything else (small talk, weather, etc.).

You MUST respond in raw JSON format with two keys:
- "route": The name of the department (string).
- "confidence": A number between 0 and 1 indicating how confident you are in this route.
- "reasoning": A brief explanation of why you chose this route.
"""
        )

    def classify_intent(self, user_query: str) -> dict:
        """Calls the LLM to classify the intent of the user's query."""
        messages = [
            self.system_prompt,
            HumanMessage(content=user_query)
        ]
        
        response = self.llm.invoke(messages)
        
        try:
            # Parse the LLM's JSON response
            return json.loads(response.content)
        except json.JSONDecodeError as e:
            return {
                "route": "general", 
                "confidence": 0.0, 
                "reasoning": f"Failed to parse LLM response: {e}"
            }

def handle_customer_support(query: str):
    print("📞 Routing to [Customer Support Team]...")
    print(f"   Agent replies: 'I'm sorry you are experiencing issues. Let me pull up your account to assist with: {query}'")

def handle_technical_support(query: str):
    print("💻 Routing to [Technical Support Team]...")
    print(f"   Agent replies: 'Let's get this bug squashed. Have you tried turning it off and on again? Query: {query}'")

def handle_sales(query: str):
    print("💰 Routing to [Sales Team]...")
    print(f"   Agent replies: 'Great choice! Let me get you our enterprise pricing sheet for: {query}'")

def handle_general(query: str):
    print("👋 Routing to [General Chat]...")
    print(f"   Agent replies: 'Hello! How can I help you today? Query: {query}'")

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 4: The Traffic Cop (Router Agent) ===")
    
    router = RouterAgent()
    
    # Diverse set of user inputs to test the Router
    test_queries = [
        "I need a refund for my last order, it arrived broken!",
        "How much does the Pro tier cost for a team of 15?",
        "My app keeps crashing with a 500 Internal Server Error when I click save.",
        "What's the meaning of life?"
    ]
    
    for query in test_queries:
        print(f"\nUser: '{query}'")
        print("🚦 Router is analyzing intent...")
        
        # 1. Ask the LLM where to route the query
        routing_decision = router.classify_intent(query)
        
        destination = routing_decision.get("route", "general")
        confidence = routing_decision.get("confidence", 0.0)
        reasoning = routing_decision.get("reasoning", "No reasoning provided.")
        
        print(f"   [Decision: {destination}] (Confidence: {confidence})")
        print(f"   [Reasoning: {reasoning}]")
        
        # 2. Programmatically execute the chosen path based on the LLM's classification
        if destination == "customer_support":
            handle_customer_support(query)
        elif destination == "technical_support":
            handle_technical_support(query)
        elif destination == "sales":
            handle_sales(query)
        else:
            handle_general(query)
            
        print("-" * 60)

if __name__ == "__main__":
    main()
