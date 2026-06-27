from abc import ABC, abstractmethod

class BaseSkill(ABC):
    @abstractmethod
    async def execute(self, **kwargs):
        """Execute the skill with the given arguments."""
        pass
