import asyncio
import random
from src.agents.base import BaseAgent

class NotificationListener(BaseAgent):
    """An agent that listens for OS notifications and injects them into its queue."""
    
    def __init__(self, name="NotificationListener"):
        super().__init__(name)
        self._polling_task = None

    def start(self):
        super().start()
        if self._polling_task is None:
            self._polling_task = asyncio.create_task(self.mock_polling_loop())
        return self._task

    async def stop(self):
        if self._polling_task:
            self._polling_task.cancel()
            try:
                await self._polling_task
            except asyncio.CancelledError:
                pass
        await super().stop()

    async def mock_polling_loop(self):
        """A mock polling loop that occasionally injects a fake OS notification."""
        try:
            while True:
                # Wait for a random interval between 5 to 15 seconds
                await asyncio.sleep(random.uniform(5, 15))
                
                fake_notification = {
                    "app": random.choice(["Mail", "Calendar", "System"]),
                    "title": "New Notification",
                    "content": "This is a mock OS notification."
                }
                print(f"[{self.name}] Injecting fake notification: {fake_notification}")
                await self.send(fake_notification)
        except asyncio.CancelledError:
            print(f"[{self.name}] Polling loop cancelled.")

    async def handle_message(self, message):
        """Process incoming notifications."""
        if not isinstance(message, dict):
            return
            
        print(f"[{self.name}] Processing notification from {message.get('app')}: {message.get('title')}")
