from pydantic import BaseModel
from typing import Dict, Any, Optional

class AgentRequest(BaseModel):
    agent_name: str
    message: Dict[str, Any]

class AudioRequest(BaseModel):
    audio_data: str

class MemoryRequest(BaseModel):
    content: str
    metadata: Optional[Dict[str, Any]] = None
