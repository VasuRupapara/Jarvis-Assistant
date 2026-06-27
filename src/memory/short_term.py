import collections
from typing import Any

class ShortTermMemory:
    def __init__(self, maxlen: int = 100):
        self.history = collections.deque(maxlen=maxlen)

    def add_message(self, message: Any):
        self.history.append(message)

    def get_history(self):
        return list(self.history)
