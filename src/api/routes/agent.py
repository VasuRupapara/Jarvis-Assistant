from fastapi import APIRouter
from src.api.schemas.models import AgentRequest
from src.agents.orchestrator import AgentManager

router = APIRouter()
manager = AgentManager()

@router.post("/agent/dispatch")
async def dispatch_agent(request: AgentRequest):
    manager.dispatch_task(request.agent_name, request.message)
    return {"status": "dispatched", "agent_name": request.agent_name}
