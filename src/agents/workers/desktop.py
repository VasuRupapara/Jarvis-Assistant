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
        
        # If the LLM just says "draw mountain", map it
        if "mountain" in action.lower() or "mountain" in str(message).lower():
            action = "draw_mountain"
        elif "village" in action.lower() or "village" in str(message).lower():
            action = "draw_village"
            
        if action == "draw_village":
            print(f"[{self.name}] Drawing village...")
            if self.tts_q:
                await self.tts_q.put("I am opening Paint to draw a village.")
            self._open_paint_and_draw(self.draw_village)
        elif action == "draw_mountain":
            print(f"[{self.name}] Drawing mountain...")
            if self.tts_q:
                await self.tts_q.put("I am opening Paint to draw a mountain.")
            self._open_paint_and_draw(self.draw_mountain)
        else:
            print(f"[{self.name}] Unknown action: {action}")

    def _open_paint_and_draw(self, draw_func):
        """Safely opens MS Paint, centers mouse, and executes a draw function."""
        try:
            # 1. Open MS Paint via Windows Run
            pyautogui.hotkey('win', 'r')
            time.sleep(0.5)
            pyautogui.write('mspaint')
            pyautogui.press('enter')
            time.sleep(2) # Wait for Paint to open
            
            # 2. Move to center of screen so we don't accidentally click the Close button
            screen_width, screen_height = pyautogui.size()
            pyautogui.moveTo(screen_width / 2, screen_height / 2)
            
            # 3. Execute the specific drawing sequence
            draw_func()
            
        except pyautogui.FailSafeException:
            print(f"[{self.name}] PyAutoGUI FailSafe triggered. Drawing aborted.")
        except Exception as e:
            print(f"[{self.name}] Error drawing: {e}")

    def draw_village(self):
        """Draws a simple village (square house with triangle roof)."""
        distance = 200
        # Draw square house
        pyautogui.drag(distance, 0, duration=0.2)   # Right
        pyautogui.drag(0, distance, duration=0.2)   # Down
        pyautogui.drag(-distance, 0, duration=0.2)  # Left
        pyautogui.drag(0, -distance, duration=0.2)  # Up
        # Draw triangle roof
        pyautogui.drag(distance / 2, -distance / 2, duration=0.2) # Up-Right
        pyautogui.drag(distance / 2, distance / 2, duration=0.2)  # Down-Right
        
    def draw_mountain(self):
        """Draws a mountain range."""
        distance = 150
        # Draw 3 peaks
        for _ in range(3):
            pyautogui.drag(distance / 2, -distance, duration=0.2) # Up-Right
            pyautogui.drag(distance / 2, distance, duration=0.2)  # Down-Right
