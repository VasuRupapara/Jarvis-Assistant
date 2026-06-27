"""Silero VAD wrapper — ponytail:FULL (minimum that works)."""

import logging

import numpy as np

try:
    import torch
except ImportError as e:
    raise ImportError(
        "torch is required for VAD. Install with: pip install torch"
    ) from e

logger = logging.getLogger(__name__)


class SileroVAD:
    """Thin wrapper around Silero VAD model for speech detection."""

    def __init__(self, threshold: float = 0.5, sample_rate: int = 16000) -> None:
        self.threshold = threshold
        self.sample_rate = sample_rate
        # ponytail: force_reload=False avoids re-downloading on every restart
        self.model, _ = torch.hub.load(
            "snakers4/silero-vad", "silero_vad", force_reload=False
        )
        self.model.eval()
        logger.info("Silero VAD model loaded (threshold=%.2f, sr=%d)", threshold, sample_rate)

    @torch.no_grad()
    def is_speech(self, audio_chunk: np.ndarray) -> bool:
        """Return True if audio_chunk contains speech."""
        # ponytail: unsqueeze(0) gives (1, N) — Silero expects batch dim
        tensor = torch.from_numpy(audio_chunk).float().unsqueeze(0)
        confidence: float = self.model(tensor, self.sample_rate).item()
        return confidence >= self.threshold

    def reset_states(self) -> None:
        """Reset Silero internal GRU states between utterances."""
        self.model.reset_states()


def filter_speech(chunks: list[np.ndarray], vad: SileroVAD) -> list[np.ndarray]:
    """Return only chunks classified as speech. ponytail: one-liner, no loop bloat."""
    return [c for c in chunks if vad.is_speech(c)]
