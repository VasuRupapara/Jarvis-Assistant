import asyncio
from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """Base class for all agents following the Actor model."""
    def __init__(self, name: str, tts_q: asyncio.Queue = None):
        self.name = name
        self.tts_q = tts_q
        self.inbox = asyncio.Queue()
        self._task = None

    async def send(self, message):
        """Send a message to the agent's inbox."""
        await self.inbox.put(message)

    def start(self):
        """Start the agent's event loop."""
        if self._task is None:
            self._task = asyncio.create_task(self.run())
        return self._task

    async def stop(self):
        """Stop the agent by sending a poison pill."""
        await self.inbox.put(None)
        if self._task:
            await self._task

    async def run(self):
        """The agent's main loop."""
        while True:
            message = await self.inbox.get()
            if message is None: # Poison pill to stop the agent
                self.inbox.task_done()
                break
            
            try:
                await self.handle_message(message)
            except Exception as e:
                print(f"[{self.name}] Error handling message: {e}")
            finally:
                self.inbox.task_done()

    @abstractmethod
    async def handle_message(self, message):
        """Handle an incoming message. Must be implemented by subclasses."""
        pass
