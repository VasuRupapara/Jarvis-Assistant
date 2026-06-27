from fastapi import APIRouter
from src.api.schemas.models import AudioRequest

router = APIRouter()

@router.post("/audio/ingest")
async def ingest_audio(request: AudioRequest):
    return {"status": "audio_ingested"}
