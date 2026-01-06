import asyncio
from openai import OpenAI
import json

client = OpenAI()

class Task:
    def __init__(self, name, prompt):
        self.name = name
        self.prompt = prompt
        self.priority = 0  # 10 = High, 1 = Low

class AIScheduler:
    def __init__(self):
        self.queue = []

    async def prioritize(self, task: Task):
        """Ask LLM to assign priority."""
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an OS Kernel. Assign priority (1-10) to this task based on urgency. Return JSON: {'priority': int}"},
                {"role": "user", "content": f"Task: {task.name}. Prompt: {task.prompt}"}
            ],
            response_format={"type": "json_object"}
        )
        prio = json.loads(response.choices[0].message.content)['priority']
        task.priority = prio
        self.queue.append(task)
        # Sort queue by priority (descending)
        self.queue.sort(key=lambda x: x.priority, reverse=True)
        print(f"🚦 Task '{task.name}' assigned Priority {prio}")

    async def run_loop(self):
        print("⚙️ Kernel Loop Running...")
        while True:
            if self.queue:
                task = self.queue.pop(0)
                print(f"🚀 Executing: {task.name} (Priority {task.priority})")
                await asyncio.sleep(1) # Simulate execution
            else:
                await asyncio.sleep(0.5)

# Usage
# kernel = AIScheduler()
# await kernel.prioritize(Task("User Query", "Where is my resume?"))
# await kernel.prioritize(Task("System Indexing", "Re-scan hard drive"))
# await kernel.run_loop()