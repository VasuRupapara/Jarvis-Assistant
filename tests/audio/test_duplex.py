import pytest
import asyncio
import numpy as np

@pytest.mark.asyncio
async def test_duplex_queues():
    audio_q = asyncio.Queue()
    tts_q = asyncio.Queue()
    
    async def mock_stt_task():
        audio = await audio_q.get()
        await tts_q.put("hello test")
        
    async def mock_tts_task():
        text = await tts_q.get()
        return text
        
    dummy_audio = np.zeros(1024, dtype=np.float32)
    await audio_q.put(dummy_audio)
    
    results = await asyncio.wait_for(
        asyncio.gather(mock_stt_task(), mock_tts_task()),
        timeout=2.0
    )
    
    assert "hello test" in results
