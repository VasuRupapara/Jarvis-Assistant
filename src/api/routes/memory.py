from fastapi import APIRouter
from src.api.schemas.models import MemoryRequest

router = APIRouter()

@router.post("/memory/store")
async def store_memory(request: MemoryRequest):
    return {"status": "stored"}

@router.get("/memory/recall")
async def recall_memory(query: str):
    return {"status": "recalled", "query": query}
