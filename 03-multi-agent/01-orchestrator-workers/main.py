import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()

class WorkerAgent:
    """A specialized worker that only knows how to do one specific type of task."""
    def __init__(self, role: str, instruction: str):
        self.role = role
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        self.system_prompt = SystemMessage(
            content=f"You are a specialized worker acting as a {self.role}.\n{instruction}"
        )

    def work(self, task: str) -> str:
        messages = [
            self.system_prompt,
            HumanMessage(content=task)
        ]
        print(f"   [{self.role.upper()}] Starting task...")
        response = self.llm.invoke(messages)
        return response.content

class OrchestratorAgent:
    """
    The 'Boss' agent. It doesn't do the work itself. 
    It breaks down a large goal and delegates tasks to specific workers.
    """
    def __init__(self, workers: dict[str, WorkerAgent]):
        self.workers = workers
        # Orchestrator needs strict output to parse delegations
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro", 
            model_kwargs={"response_mime_type": "application/json"}
        )
        
        worker_descriptions = "\n".join([f"- {name}" for name in workers.keys()])
        
        self.system_prompt = SystemMessage(
            content=f"""You are the Orchestrator. 
Your job is to read a large project request and delegate sub-tasks to your specialized workers.
Do not do the work yourself. 

Available workers:
{worker_descriptions}

You MUST respond in raw JSON format with a list of tasks.
Example:
{{
  "tasks": [
    {{"worker": "Researcher", "instruction": "Find 3 facts about Mars."}},
    {{"worker": "Writer", "instruction": "Write an intro based on the facts."}}
  ]
}}"""
        )

    def orchestrate(self, project_goal: str):
        print("👔 [Orchestrator] Analyzing project and delegating tasks...")
        
        messages = [
            self.system_prompt,
            HumanMessage(content=f"Project Goal: {project_goal}")
        ]
        
        response = self.llm.invoke(messages)
        
        try:
            delegation_plan = json.loads(response.content)
            tasks = delegation_plan.get("tasks", [])
        except json.JSONDecodeError as e:
            print(f"Error parsing delegation plan: {e}")
            return

        print("\n📋 [Orchestrator] Delegation Plan Created:")
        for t in tasks:
            print(f"  -> {t['worker']}: {t['instruction']}")
            
        print("\n" + "="*50)
        
        # Execute the delegation plan sequentially
        accumulated_results = []
        for i, task in enumerate(tasks, 1):
            worker_name = task.get("worker")
            instruction = task.get("instruction")
            
            if worker_name not in self.workers:
                print(f"⚠️ Orchestrator tried to use unknown worker '{worker_name}'. Skipping.")
                continue
                
            worker = self.workers[worker_name]
            
            # If there are previous results, pass them as context to the next worker
            context = ""
            if accumulated_results:
                context = "\n\nContext from previous workers:\n" + "\n".join(accumulated_results)
                
            final_instruction = instruction + context
            
            # The worker does their job
            result = worker.work(final_instruction)
            print(f"   [{worker_name.upper()}] Finished. Result length: {len(result)} chars")
            
            accumulated_results.append(f"--- Result from {worker_name} ---\n{result}")
            
        print("="*50)
        print("\n✅ [Orchestrator] Project Complete. Final Output Compiled:\n")
        print("\n".join(accumulated_results))

def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Please add it to your .env file.")
        return

    print("=== Quest 7: The Foreperson (Hierarchical Agents) ===\n")
    
    # 1. Hire our specialized workers
    researcher = WorkerAgent(
        role="Researcher", 
        instruction="Search your knowledge base for accurate, factual information. Return only bullet points."
    )
    
    writer = WorkerAgent(
        role="Writer", 
        instruction="Take provided facts and turn them into an engaging, dramatic narrative paragraph."
    )
    
    translator = WorkerAgent(
        role="Translator",
        instruction="Translate the provided text into French. Do not add any extra commentary."
    )
    
    # Register workers in a dictionary
    available_workers = {
        "Researcher": researcher,
        "Writer": writer,
        "Translator": translator
    }
    
    # 2. Assign workers to the Orchestrator
    orchestrator = OrchestratorAgent(workers=available_workers)
    
    # 3. Give the Orchestrator a big project
    project = "I need to know the history of the Eiffel Tower, written as a dramatic story, and then I need that story translated into French."
    print(f"User Request: {project}\n")
    
    orchestrator.orchestrate(project)

if __name__ == "__main__":
    main()
