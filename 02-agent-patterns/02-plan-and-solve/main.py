import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

class PlanAndSolveAgent:
    """
    An agent that implements the explicit 'Plan-and-Solve' architecture.
    It first breaks down a complex problem into steps, then executes them.
    """
    def __init__(self):
        # We use JSON mode so the planner outputs a structured list of steps
        self.planner_llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro", # Using Pro for better planning capabilities
            model_kwargs={"response_mime_type": "application/json"}
        )
        # Standard text model for executing the steps
        self.executor_llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash"
        )
        
        self.planner_prompt = SystemMessage(
            content="""You are an expert Planner. 
Given a complex user request, break it down into a logical, sequential list of steps.
Do not execute the steps, just plan them.
You MUST respond in raw JSON format with a single key "steps" which is a list of strings.
Example:
{
  "steps": [
    "Step 1: Gather information about X.",
    "Step 2: Analyze the information from Step 1.",
    "Step 3: Format the analysis into a final report."
  ]
}"""
        )
        
        self.executor_prompt = SystemMessage(
            content="""You are a diligent Executor. 
You will be given a specific task (a step from a larger plan) and the context of what has been done so far.
Your job is to execute this specific step to the best of your ability and return the result."""
        )

    def create_plan(self, user_query: str) -> list[str]:
        """Calls the Planner LLM to decompose the task."""
        print("🧠 [Planner] Analyzing request and drafting a plan...")
        messages = [
            self.planner_prompt,
            HumanMessage(content=f"Create a plan for this request: {user_query}")
        ]
        
        response = self.planner_llm.invoke(messages)
        try:
            plan_data = json.loads(response.content)
            return plan_data.get("steps", [])
        except json.JSONDecodeError as e:
            print(f"Error parsing plan: {e}")
            return []

    def execute_plan(self, user_query: str, plan: list[str]) -> str:
        """Iterates through the plan, using the Executor LLM to solve each step."""
        context = f"Original Request: {user_query}\n\nExecution History:\n"
        
        for i, step in enumerate(plan, 1):
            print(f"\n⚙️ [Executor] Executing Step {i}: {step}")
            
            # The executor sees what has been done so far, plus its current task
            execution_messages = [
                self.executor_prompt,
                HumanMessage(content=f"Context:\n{context}\n\nCurrent Task:\n{step}")
            ]
            
            step_result = self.executor_llm.invoke(execution_messages)
            
            # Update the context with the result of this step for the next step to use
            print(f"   -> Result: {step_result.content[:100]}... (truncated)")
            context += f"- Step {i} ({step}) Result:\n{step_result.content}\n\n"
            
        print("\n✅ [Executor] All steps completed.")
        return context

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 5: The Mastermind (Plan-and-Solve) ===\n")
    
    agent = PlanAndSolveAgent()
    
    # A complex query that requires multiple distinct steps to answer well
    complex_query = "Write a short sci-fi story about a robot who learns to paint. I need the character's backstory, an outline of the plot, and then the actual 3-paragraph story."
    
    print(f"User Request: {complex_query}\n")
    
    # Phase 1: Planning
    plan = agent.create_plan(complex_query)
    
    print("\n📋 Final Plan:")
    for step in plan:
        print(f"  - {step}")
        
    if not plan:
        print("Failed to generate a plan. Exiting.")
        return
        
    # Phase 2: Execution
    print("\n" + "="*50)
    final_context = agent.execute_plan(complex_query, plan)
    
    print("="*50)
    print("\n🎉 Final Accumulated Context (The Complete Output):\n")
    print(final_context)

if __name__ == "__main__":
    main()
