import asyncio
from typing import Dict, Any

class DummyAgent:
    def __init__(self, name: str):
        self.name = name

    async def handle_message(self, message: Dict[str, Any]):
        print(f"[{self.name}] Processing message: {message}")
        await asyncio.sleep(1)
        print(f"[{self.name}] Finished processing.")

class AgentManager:
    def __init__(self):
        self.running_agents: Dict[str, Any] = {}

    def get_or_create_agent(self, agent_name: str):
        if agent_name not in self.running_agents:
            self.running_agents[agent_name] = DummyAgent(agent_name)
        return self.running_agents[agent_name]

    def dispatch_task(self, agent_name: str, message: Dict[str, Any]):
        agent = self.get_or_create_agent(agent_name)
        asyncio.create_task(agent.handle_message(message))
