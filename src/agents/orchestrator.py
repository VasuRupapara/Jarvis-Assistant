import asyncio
from typing import Dict, Any
from src.agents.workers.scraper import WebScraperAgent
from src.agents.workers.desktop import DesktopAgent

class AgentManager:
    def __init__(self, tts_q: asyncio.Queue = None):
        self.tts_q = tts_q
        self.running_agents: Dict[str, Any] = {}

    def get_or_create_agent(self, agent_name: str):
        if agent_name not in self.running_agents:
            if agent_name == "WebScraperAgent":
                agent = WebScraperAgent(tts_q=self.tts_q)
            elif agent_name == "DesktopAgent":
                agent = DesktopAgent(tts_q=self.tts_q)
            else:
                raise ValueError(f"Unknown agent: {agent_name}")
            self.running_agents[agent_name] = agent
        return self.running_agents[agent_name]

    def dispatch_task(self, intent: str, entities: Dict[str, Any], raw_text: str = ""):
        if intent == "WebSearch":
            agent = self.get_or_create_agent("WebScraperAgent")
            query = entities.get("query", "")
            if not query and entities:
                query = str(next(iter(entities.values())))
            # If Ollama doesn't extract a query properly, we fallback to asking directly
            if not query:
                # Use the raw utterance if entities is empty
                query = raw_text
            asyncio.create_task(agent.handle_message({"query": query}))
        elif intent == "SystemControl":
            agent = self.get_or_create_agent("DesktopAgent")
            action = entities.get("action", "draw_village")
            asyncio.create_task(agent.handle_message({"action": action}))
        else:
            print(f"No agent for intent: {intent}")
            if self.tts_q:
                self.tts_q.put_nowait(f"I'm sorry, I don't know how to handle the {intent} intent yet.")
