import asyncio
import logging
import numpy as np
import sys
import os

# Add project root to sys.path so 'config' and 'src' modules can be found
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.settings import settings
from src.audio.stream import AudioStream
from src.audio.vad import SileroVAD
from src.audio.wake_word import WakeWordDetector
from src.audio.stt import WhisperSTT
from src.audio.tts import PiperTTS
from src.brain.router import route_intent

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

async def main():
    logger.info("Initializing Jarvis Phase 1...")
    
    audio_stream = AudioStream(settings)
    vad = SileroVAD(threshold=settings.vad_threshold)
    detector = WakeWordDetector(wake_word=settings.wake_word)
    stt = WhisperSTT(model_size=settings.whisper_model)
    tts = PiperTTS(model_path=settings.piper_model_path)
    
    audio_q = asyncio.Queue()
    tts_q = asyncio.Queue()
    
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
                    await asyncio.sleep(0.5)  # Wait for room echo/hardware buffers to clear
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
                
                # 45 chunks * 32ms = ~1.4s of silence after speech to stop.
                # 150 chunks * 32ms = ~4.8s timeout if no speech detected at all.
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
                
                # Semantic routing via the local LLM
                route_data = await route_intent(clean_text)
                intent = route_data.get("intent", "Unknown")
                entities = route_data.get("entities", {})
                
                logger.info(f"Routed Intent: {intent} | Entities: {entities}")
                
                response = f"I detected the {intent} intent."
                await tts_q.put(response)
            audio_q.task_done()
            
    async def tts_task():
        while True:
            text = await tts_q.get()
            logger.info(f"Jarvis: {text}")
            await tts.speak(text)
            tts_q.task_done()
            
    try:
        await asyncio.gather(listen_task(), stt_task(), tts_task())
    except asyncio.CancelledError:
        pass
    finally:
        audio_stream.stop()
        logger.info("Shutting down Jarvis.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
