import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

class ReflectionAgent:
    """
    An agent architecture featuring a Generator and a Critic.
    The Generator creates content, and the Critic evaluates it.
    If the Critic finds flaws, it sends feedback to the Generator to try again.
    """
    def __init__(self):
        # We can use the same model for both roles, just with different system prompts
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        
        self.generator_prompt = SystemMessage(
            content="""You are an expert Python Developer. 
Your job is to write clean, working Python code to solve the user's problem.
If you receive feedback from a Critic, you must update your code to fix the issues mentioned.
Return ONLY the python code, no markdown formatting or explanations."""
        )
        
        self.critic_prompt = SystemMessage(
            content="""You are a strict Code Reviewer.
Evaluate the provided Python code based on the original request.
Check for:
1. Does it meet all requirements of the request?
2. Are there edge cases missed?
3. Is it syntactically correct?

If the code is PERFECT, respond with exactly: "APPROVED"
If the code has flaws, provide a concise list of actionable feedback for the developer to fix."""
        )

    def generate_code(self, request: str, feedback: str = None) -> str:
        """Acts as the Developer."""
        prompt = f"Original Request: {request}"
        if feedback:
            prompt += f"\n\nCritic Feedback to address:\n{feedback}"
            
        messages = [
            self.generator_prompt,
            HumanMessage(content=prompt)
        ]
        
        response = self.llm.invoke(messages)
        # Strip out markdown code blocks if the LLM accidentally includes them
        code = response.content.replace("```python", "").replace("```", "").strip()
        return code

    def review_code(self, request: str, code: str) -> str:
        """Acts as the Critic."""
        messages = [
            self.critic_prompt,
            HumanMessage(content=f"Original Request: {request}\n\nCode to review:\n{code}")
        ]
        
        response = self.llm.invoke(messages)
        return response.content.strip()

    def run_reflection_loop(self, user_request: str, max_iterations: int = 3):
        """Runs the Generator-Critic loop until approval or max iterations."""
        print(f"Goal: {user_request}\n")
        
        current_code = ""
        feedback = None
        
        for iteration in range(1, max_iterations + 1):
            print(f"--- Iteration {iteration} ---")
            
            # 1. Generation Phase
            print("👨‍💻 [Generator] Writing code...")
            current_code = self.generate_code(user_request, feedback)
            print("--- Generated Code ---")
            print(current_code)
            print("----------------------")
            
            # 2. Critique Phase
            print("🧐 [Critic] Reviewing code...")
            critique = self.review_code(user_request, current_code)
            
            if critique == "APPROVED":
                print("✅ [Critic] Output: APPROVED!")
                print("\n🎉 Final Perfected Code:")
                print(current_code)
                return current_code
            else:
                print("❌ [Critic] Output: Needs Work.")
                print(f"Feedback: {critique}\n")
                # Pass the critique as feedback for the next generation loop
                feedback = critique
                
        print("\n⚠️ [System] Reached maximum iterations. Final code may not be perfect.")
        return current_code

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 6: The Perfectionist (Reflection & Self-Correction) ===\n")
    
    agent = ReflectionAgent()
    
    # A tricky request that a base LLM might get slightly wrong on the first try
    # (e.g. forgetting to handle negative numbers or empty lists)
    tricky_request = "Write a Python function `find_max` that takes a list of integers and returns the highest number. It must handle empty lists by returning None, and it must work with negative numbers."
    
    agent.run_reflection_loop(tricky_request, max_iterations=3)

if __name__ == "__main__":
    main()
