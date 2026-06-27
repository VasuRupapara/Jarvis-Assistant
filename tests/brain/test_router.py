import pytest
from unittest.mock import patch
from src.brain.router import route_intent

@pytest.mark.asyncio
async def test_route_intent_success():
    with patch("src.brain.router.generate_json") as mock_generate_json:
        mock_generate_json.return_value = {
            "intent": "WebSearch",
            "entities": {"query": "python asyncio"}
        }
        
        result = await route_intent("search for python asyncio")
        assert result["intent"] == "WebSearch"
        assert result["entities"] == {"query": "python asyncio"}

@pytest.mark.asyncio
async def test_route_intent_missing_keys():
    with patch("src.brain.router.generate_json") as mock_generate_json:
        mock_generate_json.return_value = {}
        
        result = await route_intent("hello")
        assert result["intent"] == "Chat"
        assert result["entities"] == {}

@pytest.mark.asyncio
async def test_route_intent_invalid_intent():
    with patch("src.brain.router.generate_json") as mock_generate_json:
        mock_generate_json.return_value = {
            "intent": "UnknownIntent",
            "entities": []
        }
        
        result = await route_intent("something")
        assert result["intent"] == "Chat"
        assert result["entities"] == {}
