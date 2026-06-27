from src.brain.llm_client import generate_json
from src.brain.prompts.router_prompt import ROUTER_SYSTEM_PROMPT

async def route_intent(text: str) -> dict:
    result = await generate_json(prompt=text, system=ROUTER_SYSTEM_PROMPT)
    
    intent = result.get("intent", "Chat")
    if intent not in ["WebSearch", "DocClone", "SystemControl", "Chat"]:
        intent = "Chat"
        
    entities = result.get("entities", {})
    if not isinstance(entities, dict):
        entities = {}
        
    return {
        "intent": intent,
        "entities": entities
    }
