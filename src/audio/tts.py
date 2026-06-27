"""
# ponytail: Simple async wrapper for piper-tts using sounddevice.
"""
import asyncio
import logging
import numpy as np

logger = logging.getLogger(__name__)

try:
    import sounddevice as sd
except ImportError:
    sd = None
    logger.warning("sounddevice not installed. TTS will not be able to play audio.")

try:
    from piper import PiperVoice
except ImportError:
    PiperVoice = None
    logger.warning("piper-tts not installed. Install with: pip install piper-tts")


class PiperTTS:
    def __init__(self, model_path: str = "data/models/en_US-lessac-medium.onnx", use_cuda: bool = False):
        if PiperVoice is None:
            raise ImportError("piper-tts is required but not installed.")
        
        self.model_path = model_path
        # ponytail: ignoring use_cuda to keep it minimal
        self.voice = PiperVoice.load(self.model_path)
        logger.info(f"Loaded Piper TTS model from {self.model_path}")

    async def speak(self, text: str) -> None:
        """Asynchronously synthesize and play speech without blocking the event loop."""
        await asyncio.to_thread(self._synthesize_and_play, text)

    def _synthesize_and_play(self, text: str) -> None:
        """Synchronously synthesize and play audio. Runs in a thread."""
        try:
            chunks = list(self.voice.synthesize(text))
            
            if not chunks:
                return

            if sd is not None:
                # Concatenate numpy int16 arrays from each chunk
                arrays = [chunk.audio_int16_array for chunk in chunks]
                audio_array = np.concatenate(arrays)
                
                # Play using sounddevice
                sd.play(audio_array, samplerate=self.voice.config.sample_rate)
                sd.wait()
            else:
                logger.error("sounddevice is not available to play audio.")
                
        except Exception as e:
            logger.error(f"Error during TTS synthesis/playback: {e}")
