"""Tests for the WakeWordDetector.

# ponytail: mocked openwakeword, no real model downloads needed.
"""
from unittest.mock import MagicMock, patch
import pytest
import numpy as np

from src.audio.wake_word import WakeWordDetector


@pytest.fixture
def mock_detector():
    with patch("src.audio.wake_word.openwakeword.Model") as mock_model_class:
        mock_instance = MagicMock()
        mock_instance.predict.return_value = {"jarvis": 0.9}
        mock_model_class.return_value = mock_instance
        
        detector = WakeWordDetector(wake_word="jarvis", threshold=0.5)
        return detector


def test_detect_above_threshold_returns_true(mock_detector):
    chunk = np.zeros(1024, dtype=np.float32)
    assert mock_detector.detect(chunk) is True


def test_detect_below_threshold_returns_false(mock_detector):
    mock_detector.model.predict.return_value = {"jarvis": 0.2}
    chunk = np.zeros(1024, dtype=np.float32)
    assert mock_detector.detect(chunk) is False


def test_detect_missing_key_returns_false(mock_detector):
    mock_detector.model.predict.return_value = {}
    chunk = np.zeros(1024, dtype=np.float32)
    assert mock_detector.detect(chunk) is False


@pytest.mark.asyncio
async def test_watch_yields_on_trigger(mock_detector):
    # Mock stream yielding 3 chunks
    async def mock_stream():
        yield np.zeros(10, dtype=np.float32)
        yield np.zeros(10, dtype=np.float32)
        yield np.ones(10, dtype=np.float32)  # the trigger chunk

    # Sequence of returns: False, False, True
    mock_detector.model.predict.side_effect = [
        {"jarvis": 0.2},
        {"jarvis": 0.2},
        {"jarvis": 0.9},
    ]

    yielded_chunks = []
    async for chunk in mock_detector.watch(mock_stream()):
        yielded_chunks.append(chunk)

    assert len(yielded_chunks) == 1
    np.testing.assert_array_equal(yielded_chunks[0], np.ones(10, dtype=np.float32))
    assert mock_detector.model.reset.called


@pytest.mark.asyncio
async def test_watch_yields_nothing_when_no_trigger(mock_detector):
    async def mock_stream():
        for _ in range(3):
            yield np.zeros(10, dtype=np.float32)

    mock_detector.model.predict.return_value = {"jarvis": 0.1}

    yielded_chunks = [chunk async for chunk in mock_detector.watch(mock_stream())]
    assert len(yielded_chunks) == 0
