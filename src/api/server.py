import asyncio
import logging
import numpy as np
from contextlib import asynccontextmanager

from fastapi import FastAPI
from config.settings import settings
from src.audio.stream import AudioStream
from src.audio.vad import SileroVAD
from src.audio.wake_word import WakeWordDetector
from src.audio.stt import WhisperSTT
from src.audio.tts import PiperTTS
from src.brain.router import route_intent
from src.agents.orchestrator import AgentManager

from src.api.routes import agent, audio, memory
from src.api.middleware import RequestTimeMiddleware

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize background task components
    logger.info("Initializing Jarvis Phase 1...")
    audio_stream = AudioStream(settings)
    vad = SileroVAD(threshold=settings.vad_threshold)
    detector = WakeWordDetector(wake_word=settings.wake_word, threshold=settings.wake_word_threshold)
    stt = WhisperSTT(model_size=settings.whisper_model)
    tts = PiperTTS(model_path=settings.piper_model_path)
    
    audio_q = asyncio.Queue()
    tts_q = asyncio.Queue()
    
    agent_manager = AgentManager(tts_q=tts_q)

    async def listen_task():
        recording = False
        has_spoken = False
        speech_buffer = []
        silence_chunks = 0
        
        logger.info("Listening for wake word...")
        async for chunk in audio_stream.stream_chunks():
            if not recording:
                if detector.detect(chunk):
                    logger.info("Wake word detected, listening...")
                    await tts.speak("Yes sir")
                    await asyncio.sleep(0.5)
                    audio_stream.flush()
                    recording = True
                    has_spoken = False
                    speech_buffer = []
                    silence_chunks = 0
            else:
                speech_buffer.append(chunk)
                if vad.is_speech(chunk):
                    has_spoken = True
                    silence_chunks = 0
                elif has_spoken:
                    silence_chunks += 1
                
                if (has_spoken and silence_chunks > 45) or (not has_spoken and len(speech_buffer) > 150):
                    recording = False
                    if has_spoken:
                        logger.info("Silence detected. Transcribing...")
                        audio_array = np.concatenate(speech_buffer)
                        await audio_q.put(audio_array)
                    else:
                        logger.info("No speech detected. Returning to wake word...")
                        
                    logger.info("Listening for wake word again...")
                    
    async def stt_task():
        while True:
            audio_array = await audio_q.get()
            text = await asyncio.to_thread(stt.transcribe, audio_array)
            if text and text.strip():
                clean_text = text.strip()
                logger.info(f"User: {clean_text}")
                
                route_data = await route_intent(clean_text)
                intent = route_data.get("intent", "Unknown")
                entities = route_data.get("entities", {})
                
                logger.info(f"Routed Intent: {intent} | Entities: {entities}")
                
                # Dispatch to AgentManager instead of blindly responding
                agent_manager.dispatch_task(intent, entities, clean_text)
                
            audio_q.task_done()
            
    async def tts_task():
        while True:
            text = await tts_q.get()
            logger.info(f"Jarvis: {text}")
            await tts.speak(text)
            tts_q.task_done()
            
    tasks = [
        asyncio.create_task(listen_task()),
        asyncio.create_task(stt_task()),
        asyncio.create_task(tts_task())
    ]
    
    yield
    
    # Shutdown
    logger.info("Shutting down Jarvis.")
    audio_stream.stop()
    for task in tasks:
        task.cancel()

app = FastAPI(title="Jarvis API", version="1.0.0", lifespan=lifespan)

app.add_middleware(RequestTimeMiddleware)

app.include_router(agent.router)
app.include_router(audio.router)
app.include_router(memory.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.server:app", host="0.0.0.0", port=8000, reload=True)
