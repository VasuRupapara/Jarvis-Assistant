"""
# ponytail: Tests for PiperTTS without needing real model or audio hardware.
"""
import pytest
import asyncio
from unittest.mock import patch, MagicMock
import numpy as np

# Import the module to test
from src.audio.tts import PiperTTS

@pytest.fixture(scope="function")
def mock_tts():
    with patch("src.audio.tts.PiperVoice") as mock_piper_class:
        # Create a mock voice instance
        mock_voice = MagicMock()
        mock_voice.config.sample_rate = 22050
        mock_voice.synthesize_stream_raw.return_value = [b'\x00\x00' * 10]
        
        # Make PiperVoice.load return our mock voice
        mock_piper_class.load.return_value = mock_voice
        
        # Instantiate PiperTTS while PiperVoice is patched
        return PiperTTS(model_path="dummy.onnx")


@pytest.mark.asyncio
async def test_speak_runs_asynchronously(mock_tts):
    with patch("src.audio.tts.sd.play") as mock_play, patch("src.audio.tts.sd.wait") as mock_wait:
        await mock_tts.speak("hello")
        
        # Verify synthesize_stream_raw was called
        mock_tts.voice.synthesize_stream_raw.assert_called_once_with("hello")
        
        # Verify sounddevice was used
        mock_play.assert_called_once()
        mock_wait.assert_called_once()


@pytest.mark.asyncio
async def test_speak_handles_exception_gracefully(mock_tts):
    # Make synthesize_stream_raw raise an exception
    mock_tts.voice.synthesize_stream_raw.side_effect = Exception("Test synthesis error")
    
    with patch("src.audio.tts.sd.play") as mock_play:
        # Should not raise an exception, just log the error and not crash the event loop
        await mock_tts.speak("hello")
        
        # Verify play was NOT called because it errored during synthesis
        mock_play.assert_not_called()
