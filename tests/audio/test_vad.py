"""Tests for SileroVAD wrapper — no real model download (mocked)."""

import numpy as np
import pytest
import torch
from unittest.mock import MagicMock, patch, call

from src.audio.vad import SileroVAD, filter_speech


@pytest.fixture
def mock_vad(monkeypatch):
    """SileroVAD with torch.hub.load patched — no network, no disk."""
    mock_model = MagicMock()
    mock_model.return_value = torch.tensor(0.8)  # default: high-confidence speech
    mock_model.reset_states = MagicMock()

    # hub.load returns (model, utils) — ponytail: utils unused, just return dummy tuple
    with patch("torch.hub.load", return_value=(mock_model, None)):
        vad = SileroVAD(threshold=0.5)

    return vad


def _chunk(n: int = 512) -> np.ndarray:
    """Helper: float32 zeros of length n."""
    return np.zeros(n, dtype=np.float32)


# ---------------------------------------------------------------------------
# Core inference
# ---------------------------------------------------------------------------

def test_is_speech_above_threshold(mock_vad: SileroVAD) -> None:
    """Confidence 0.8 >= threshold 0.5 → True."""
    assert mock_vad.is_speech(_chunk()) is True


def test_is_silence_below_threshold(mock_vad: SileroVAD) -> None:
    """Confidence 0.2 < threshold 0.5 → False."""
    mock_vad.model.return_value = torch.tensor(0.2)
    assert mock_vad.is_speech(_chunk()) is False


# ---------------------------------------------------------------------------
# State management
# ---------------------------------------------------------------------------

def test_reset_states_called(mock_vad: SileroVAD) -> None:
    """reset_states() must delegate to model.reset_states() exactly once."""
    mock_vad.reset_states()
    mock_vad.model.reset_states.assert_called_once()


# ---------------------------------------------------------------------------
# filter_speech
# ---------------------------------------------------------------------------

def test_filter_speech_removes_silence(mock_vad: SileroVAD) -> None:
    """4 chunks with alternating confidence [0.8, 0.2, 0.9, 0.1] → 2 speech chunks."""
    confidences = [torch.tensor(v) for v in [0.8, 0.2, 0.9, 0.1]]
    mock_vad.model.side_effect = confidences

    chunks = [_chunk() for _ in range(4)]
    result = filter_speech(chunks, mock_vad)

    assert len(result) == 2
    # ponytail: identity check — same objects, not copies
    assert result[0] is chunks[0]
    assert result[1] is chunks[2]


# ---------------------------------------------------------------------------
# Input shape
# ---------------------------------------------------------------------------

def test_input_shape_correct(mock_vad: SileroVAD) -> None:
    """Model must receive a (1, N) tensor — Silero's expected batch shape."""
    chunk = _chunk(512)
    mock_vad.is_speech(chunk)

    args, _ = mock_vad.model.call_args
    tensor_arg: torch.Tensor = args[0]
    assert tensor_arg.shape == (1, 512)
    assert tensor_arg.dtype == torch.float32
