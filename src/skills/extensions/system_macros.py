import asyncio

from src.skills.base_skill import BaseSkill

class VolumeControlSkill(BaseSkill):
    """A mock skill to control system volume."""
    
    async def execute(self, level: int = 50, **kwargs):
        print(f"Mock: Setting system volume to {level}%")
        await asyncio.sleep(0.1) # Simulate some async work
        return f"Volume set to {level}%"
