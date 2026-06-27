import pytest
from unittest.mock import patch, MagicMock
import numpy as np
from src.audio.stt import WhisperSTT

@pytest.fixture
def mock_stt():
    with patch("src.audio.stt.WhisperModel") as MockModel:
        # Create a mock model instance
        mock_instance = MagicMock()
        MockModel.return_value = mock_instance
        
        # Setup default successful response
        mock_segments = [MagicMock(text=" hello"), MagicMock(text=" world")]
        mock_info = MagicMock()
        mock_instance.transcribe.return_value = (mock_segments, mock_info)
        
        # stt using the mocked WhisperModel
        stt = WhisperSTT(model_size="base.en")
        yield stt

def test_transcribe_returns_concatenated_text(mock_stt):
    audio = np.zeros(16000)
    result = mock_stt.transcribe(audio)
    assert result == "hello world"

def test_transcribe_empty_segments_returns_empty_string(mock_stt):
    mock_stt.model.transcribe.return_value = ([], MagicMock())
    audio = np.zeros(16000)
    result = mock_stt.transcribe(audio)
    assert result == ""

def test_transcribe_handles_exception(mock_stt):
    mock_stt.model.transcribe.side_effect = Exception("Mock error")
    audio = np.zeros(16000)
    result = mock_stt.transcribe(audio)
    assert result == ""
