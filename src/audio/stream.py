"""Continuous audio capture: RingBuffer + AudioStream.

# ponytail: collections.deque for ring buffer (stdlib), asyncio.Queue for
#            thread→async bridge — no custom queue or circular buffer needed.
"""
from __future__ import annotations

import asyncio
import collections
import logging
import threading
from typing import AsyncGenerator

import numpy as np
import sounddevice as sd

from config.settings import Settings

logger = logging.getLogger(__name__)


class RingBuffer:
    """Thread-safe ring buffer backed by collections.deque.

    # ponytail: maxlen does the overflow eviction — no manual index math.
    """

    def __init__(self, maxlen: int) -> None:
        self._buf: collections.deque[np.ndarray] = collections.deque(maxlen=maxlen)
        self._lock = threading.Lock()

    def write(self, data: np.ndarray) -> None:
        with self._lock:
            self._buf.append(data)

    def read_all(self) -> np.ndarray:
        with self._lock:
            if not self._buf:
                return np.array([], dtype=np.float32)
            out = np.concatenate(list(self._buf))
            self._buf.clear()
            return out


class AudioStream:
    """Captures audio from sounddevice and exposes an async generator of chunks."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._stream: sd.InputStream | None = None
        # asyncio.Queue is created fresh per stream_chunks call so the same
        # AudioStream can be restarted safely.
        self._queue: asyncio.Queue[np.ndarray] | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._callback_buffer: np.ndarray = np.array([], dtype=np.float32)

    # ------------------------------------------------------------------
    # Computed properties
    # ------------------------------------------------------------------

    @property
    def sample_rate(self) -> int:
        return self._settings.sample_rate

    @property
    def chunk_frames(self) -> int:
        # ponytail: integer division — no float conversion needed.
        return self._settings.sample_rate * self._settings.chunk_ms // 1000

    @property
    def device_index(self) -> int:
        return self._settings.audio_device_index

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Open the sounddevice input stream."""
        logger.info(
            "Opening audio stream: device=%d sr=%d chunk_frames=%d",
            self.device_index,
            self.sample_rate,
            self.chunk_frames,
        )
        try:
            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                blocksize=self.chunk_frames,
                device=self.device_index,
                channels=1,
                dtype="float32",
                callback=self._callback,
            )
            self._stream.start()
        except sd.PortAudioError as exc:
            logger.error("Failed to open audio device: %s", exc)
            raise

    def stop(self) -> None:
        """Close the sounddevice input stream cleanly."""
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
            logger.info("Audio stream stopped.")

    # ------------------------------------------------------------------
    # Internal callback (runs on sounddevice thread)
    # ------------------------------------------------------------------

    def _put_chunk(self, data: np.ndarray) -> None:
        if self._queue is not None:
            try:
                self._queue.put_nowait(data)
            except asyncio.QueueFull:
                logger.warning("Audio queue full — dropping chunk.")

    def _callback(
        self,
        indata: np.ndarray,
        frames: int,  # noqa: ARG002  # ponytail: required by sd API, unused here
        time,         # noqa: ARG002
        status: sd.CallbackFlags,
    ) -> None:
        if status:
            logger.warning("sounddevice status: %s", status)
            
        flat_data = indata.flatten()
        if flat_data.size == 0:
            return
            
        self._callback_buffer = np.concatenate((self._callback_buffer, flat_data))
        
        while len(self._callback_buffer) >= self.chunk_frames:
            chunk = self._callback_buffer[:self.chunk_frames]
            self._callback_buffer = self._callback_buffer[self.chunk_frames:]
            if getattr(self, "_loop", None) is not None:
                self._loop.call_soon_threadsafe(self._put_chunk, chunk)

    # ------------------------------------------------------------------
    # Async generator
    # ------------------------------------------------------------------

    async def stream_chunks(self) -> AsyncGenerator[np.ndarray, None]:
        """Yield float32 numpy chunks from the microphone indefinitely."""
        self._loop = asyncio.get_running_loop()
        self._queue = asyncio.Queue(maxsize=64)  # ponytail: 64-chunk backpressure cap
        
        if self._stream is None:
            self.start()
        try:
            while True:
                chunk = await self._queue.get()
                yield chunk
        finally:
            self.stop()
            self._queue = None
            self._loop = None

    def flush(self) -> None:
        """Empty the audio queue and buffer."""
        if self._queue is not None:
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except asyncio.QueueEmpty:
                    break
        self._callback_buffer = np.array([], dtype=np.float32)
