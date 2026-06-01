"""
NEO AGI System - Memory Module
Stores and retrieves conversation history
"""

from collections import deque
from datetime import datetime


class Memory:
    def __init__(self, max_entries: int = 20):
        """Initialize memory with a rolling buffer."""
        self.history = deque(maxlen=max_entries)
        print("[MEMORY] Memory module initialized.")

    def save(self, user_input: str, neo_response: str):
        """Save a user/NEO exchange with a timestamp."""
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "user": user_input,
            "neo": neo_response,
        }
        self.history.append(entry)
        print(f"[MEMORY] Saved entry #{len(self.history)}")

    def get_recent(self, n: int = 5) -> list:
        """Return the last n exchanges as a list."""
        entries = list(self.history)
        return entries[-n:] if len(entries) >= n else entries

    def get_all(self) -> list:
        """Return full conversation history."""
        return list(self.history)

    def clear(self):
        """Wipe memory."""
        self.history.clear()
        print("[MEMORY] Memory cleared.")

    def summary(self) -> str:
        """Return a short summary string for display."""
        return f"{len(self.history)} conversation(s) stored."
