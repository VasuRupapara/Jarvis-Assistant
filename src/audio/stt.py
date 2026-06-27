import logging
import numpy as np

try:
    from faster_whisper import WhisperModel
except ImportError:
    raise ImportError("faster_whisper is required. Install with: pip install faster-whisper")

logger = logging.getLogger(__name__)

class WhisperSTT:
    def __init__(self, model_size: str = "base.en", device: str = "cpu", compute_type: str = "int8"):
        # ponytail: minimal initialization to get stt working
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        logger.info(f"Loaded faster-whisper model '{model_size}' on '{device}'")

    def transcribe(self, audio: np.ndarray) -> str:
        try:
            # ponytail: just concatenate text and return, simple error handling
            segments, _info = self.model.transcribe(audio, vad_filter=True)
            return " ".join(segment.text.strip() for segment in segments).strip()
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return ""
