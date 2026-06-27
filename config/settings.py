"""Settings loaded from environment variables.

# ponytail: stdlib dataclasses + os.getenv — Pydantic not needed for this shape.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

# ponytail: simple stdlib .env loader
env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


@dataclass
class Settings:
    audio_device_index: int = field(
        default_factory=lambda: int(os.getenv("AUDIO_DEVICE_INDEX", "0"))
    )
    sample_rate: int = field(
        default_factory=lambda: int(os.getenv("SAMPLE_RATE", "16000"))
    )
    chunk_ms: int = field(
        default_factory=lambda: int(os.getenv("CHUNK_MS", "32"))
    )
    vad_threshold: float = field(
        default_factory=lambda: float(os.getenv("VAD_THRESHOLD", "0.5"))
    )
    wake_word_threshold: float = field(
        default_factory=lambda: float(os.getenv("WAKE_WORD_THRESHOLD", "0.5"))
    )
    wake_word: str = field(
        default_factory=lambda: os.getenv("WAKE_WORD", "hey_jarvis")
    )
    whisper_model: str = field(
        default_factory=lambda: os.getenv("WHISPER_MODEL", "base.en")
    )
    piper_model_path: str = field(
        default_factory=lambda: os.getenv(
            "PIPER_MODEL_PATH", "data/models/en_US-lessac-medium.onnx"
        )
    )
    ollama_url: str = field(
        default_factory=lambda: os.getenv("OLLAMA_URL", "http://localhost:11434")
    )
    ollama_model: str = field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "llama3:latest")
    )


# Module-level singleton — import this everywhere rather than re-constructing.
settings = Settings()
