"""OpenWakeWord detector wrapper.

# ponytail: simple async generator filter, no event/callback system.
"""
import asyncio
import logging
from typing import AsyncGenerator

import numpy as np

try:
    import openwakeword
except ImportError:
    raise ImportError(
        "openwakeword is not installed. Please install it with: pip install openwakeword"
    )

logger = logging.getLogger(__name__)


class WakeWordDetector:
    def __init__(self, wake_word: str = "jarvis", threshold: float = 0.5):
        self.wake_word = wake_word
        self.threshold = threshold
        
        logger.info(f"Loading OpenWakeWord model for: {wake_word}")
        
        # openwakeword defaults to searching for .tflite models if given a string name.
        # Since tflite-runtime doesn't have an official wheel for python 3.12 on windows,
        # we will directly provide the ONNX model path for the built-in models.
        import os
        model_path = os.path.join(
            os.path.dirname(openwakeword.__file__), 
            "resources", 
            "models", 
            f"{wake_word}_v0.1.onnx"
        )
        if not os.path.exists(model_path):
            # Fallback for "jarvis" to "hey_jarvis" and "mycroft" to "hey_mycroft"
            model_path = os.path.join(
                os.path.dirname(openwakeword.__file__), 
                "resources", 
                "models", 
                f"hey_{wake_word}_v0.1.onnx"
            )
            # update wake_word so dictionary lookup works
            if os.path.exists(model_path):
                self.wake_word = f"hey_{wake_word}_v0.1"
                
        # the model dictionary keys are the base model filenames without extension
        self.model_key = os.path.basename(model_path).replace(".onnx", "")
        self.wake_word = self.model_key
        
        self.model = openwakeword.Model(
            wakeword_models=[model_path],
            inference_framework="onnx"
        )
        
    def detect(self, audio_chunk: np.ndarray) -> bool:
        """Run prediction on a single chunk and return True if threshold exceeded."""
        # Convert float32 [-1.0, 1.0] to int16 [-32768, 32767] for openwakeword
        if audio_chunk.dtype == np.float32:
            chunk_int16 = (audio_chunk * 32767).astype(np.int16)
        else:
            chunk_int16 = audio_chunk
            
        predictions = self.model.predict(chunk_int16)
        
        try:
            score = predictions[self.model_key]
            if score >= self.threshold:
                if hasattr(self.model, "reset"):
                    self.model.reset()
                return True
            return False
        except KeyError:
            logger.debug(f"Wake word '{self.model_key}' not found in predictions.")
            return False

    async def watch(
        self, audio_stream: AsyncGenerator[np.ndarray, None]
    ) -> AsyncGenerator[np.ndarray, None]:
        """Consume an audio stream and yield chunks that trigger the wake word."""
        async for chunk in audio_stream:
            if self.detect(chunk):
                logger.info(f"Wake word '{self.wake_word}' detected!")
                # Reset state if the model has a reset function (openwakeword typically resets internally or handles streaming, 
                # but we could call self.model.reset() if needed. Model.reset() exists in openwakeword).
                if hasattr(self.model, "reset"):
                    self.model.reset()
                yield chunk
