import pyautogui
import time
from src.agents.base import BaseAgent

class DesktopAgent(BaseAgent):
    """An agent that interacts with the desktop GUI."""
    
    def __init__(self, name="DesktopAgent", tts_q=None):
        super().__init__(name, tts_q=tts_q)

    async def handle_message(self, message):
        """
        Expects message to be a dict with:
        - "action": The action to perform (e.g., "draw_village")
        """
        if not isinstance(message, dict) or "action" not in message:
            print(f"[{self.name}] Invalid message format.")
            return
            
        action = message["action"]
        if action == "draw_village":
            print(f"[{self.name}] Drawing village...")
            if self.tts_q:
                await self.tts_q.put("I am drawing the village now.")
            self.draw_village()
        else:
            print(f"[{self.name}] Unknown action: {action}")

    def draw_village(self):
        """
        Draws a simple village (square house with triangle roof) using pyautogui.
        Simulates drawing in a paint program.
        """
        try:
            # Give the user a moment to switch to a Paint program if testing live
            time.sleep(2)
            
            # Start position (relative to current mouse position or fixed)
            start_x, start_y = pyautogui.position()
            
            # Draw square house
            distance = 100
            pyautogui.drag(distance, 0, duration=0.5)   # Right
            pyautogui.drag(0, distance, duration=0.5)   # Down
            pyautogui.drag(-distance, 0, duration=0.5)  # Left
            pyautogui.drag(0, -distance, duration=0.5)  # Up

            # Draw triangle roof
            pyautogui.drag(distance / 2, -distance / 2, duration=0.5) # Up-Right
            pyautogui.drag(distance / 2, distance / 2, duration=0.5)  # Down-Right

        except pyautogui.FailSafeException:
            print(f"[{self.name}] PyAutoGUI FailSafe triggered. Drawing aborted.")
        except Exception as e:
            print(f"[{self.name}] Error drawing village: {e}")
