import json
import logging
import aiohttp
from config.settings import settings

logger = logging.getLogger(__name__)

async def generate_json(prompt: str, system: str = "") -> dict:
    url = f"{settings.ollama_url}/api/generate"
    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "format": "json"
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as response:
                if not response.ok:
                    error_text = await response.text()
                    logger.error(f"Ollama API error: {response.status} - {error_text}")
                    return {}
                    
                data = await response.json()
                response_text = data.get("response", "")
                if response_text:
                    return json.loads(response_text)
                return {}
    except Exception as e:
        logger.error(f"Error in LLM client: {e}")
        return {}
