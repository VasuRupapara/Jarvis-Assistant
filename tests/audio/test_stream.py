"""Tests for RingBuffer and AudioStream.

No real hardware required — sounddevice is patched out entirely.
"""
from __future__ import annotations

import asyncio
import threading
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.audio.stream import AudioStream, RingBuffer
from config.settings import Settings


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_chunk(n: int = 480) -> np.ndarray:
    """Return a float32 array of length n."""
    return np.zeros(n, dtype=np.float32)


def _make_settings(**kwargs) -> Settings:
    """Return a Settings with sensible test defaults, overridable via kwargs."""
    s = Settings()
    for k, v in kwargs.items():
        object.__setattr__(s, k, v)
    return s


# ---------------------------------------------------------------------------
# RingBuffer tests
# ---------------------------------------------------------------------------

def test_ring_buffer_write_read():
    buf = RingBuffer(maxlen=10)
    chunks = [_make_chunk(100) for _ in range(3)]
    for c in chunks:
        buf.write(c)
    out = buf.read_all()
    assert out.shape == (300,), f"Expected (300,), got {out.shape}"
    # Buffer should be cleared after read
    assert buf.read_all().shape == (0,)


def test_ring_buffer_maxlen_overflow():
    maxlen = 3
    buf = RingBuffer(maxlen=maxlen)
    # Write 5 chunks; only the last 3 should survive.
    for i in range(5):
        buf.write(np.full(10, float(i), dtype=np.float32))
    out = buf.read_all()
    # Last 3 chunks: values 2.0, 3.0, 4.0
    assert out.shape == (30,)
    assert np.all(out[:10] == 2.0)
    assert np.all(out[10:20] == 3.0)
    assert np.all(out[20:] == 4.0)


def test_ring_buffer_thread_safety():
    buf = RingBuffer(maxlen=1000)
    errors: list[Exception] = []

    def writer(value: float) -> None:
        try:
            for _ in range(50):
                buf.write(np.full(10, value, dtype=np.float32))
        except Exception as exc:  # pragma: no cover
            errors.append(exc)

    t1 = threading.Thread(target=writer, args=(1.0,))
    t2 = threading.Thread(target=writer, args=(2.0,))
    t1.start(); t2.start()
    t1.join(); t2.join()

    assert not errors, f"Thread errors: {errors}"
    out = buf.read_all()
    # Combined writes: at most 1000 frames of 10 samples each stored.
    assert out.ndim == 1
    assert out.dtype == np.float32


# ---------------------------------------------------------------------------
# AudioStream tests
# ---------------------------------------------------------------------------

def test_audio_stream_chunk_frames_calculation():
    s = _make_settings(sample_rate=16000, chunk_ms=30)
    stream = AudioStream(s)
    assert stream.chunk_frames == 16000 * 30 // 1000  # == 480


@patch("src.audio.stream.sd.InputStream")
def test_audio_stream_queue_bridge(mock_input_stream_cls):
    """Manually invoke the sounddevice callback and verify the chunk reaches the queue."""
    mock_stream_instance = MagicMock()
    mock_input_stream_cls.return_value = mock_stream_instance

    s = _make_settings(sample_rate=16000, chunk_ms=30, audio_device_index=0)
    audio = AudioStream(s)

    # Prime the queue as stream_chunks would do.
    audio._queue = asyncio.Queue(maxsize=64)

    # Simulate a sounddevice callback call.
    fake_chunk = _make_chunk(480)
    audio._callback(
        indata=fake_chunk.reshape(-1, 1),  # sd delivers (frames, channels)
        frames=480,
        time=MagicMock(),
        status=MagicMock(__bool__=lambda self: False),  # falsy status → no warning
    )

    # The callback puts a copy; retrieve it synchronously.
    result = audio._queue.get_nowait()
    assert result.shape == (480, 1)
    assert result.dtype == np.float32
