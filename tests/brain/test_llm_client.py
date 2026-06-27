import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from src.brain.llm_client import generate_json

@pytest.mark.asyncio
async def test_generate_json_success():
    with patch("aiohttp.ClientSession") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value.__aenter__.return_value = mock_session
        
        mock_response = AsyncMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = {"response": '{"key": "value"}'}
        
        mock_session.post.return_value.__aenter__.return_value = mock_response
        
        result = await generate_json("Hello")
        assert result == {"key": "value"}

@pytest.mark.asyncio
async def test_generate_json_failure():
    with patch("aiohttp.ClientSession") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value.__aenter__.return_value = mock_session
        
        mock_session.post.side_effect = Exception("Network error")
        
        result = await generate_json("Hello")
        assert result == {}
