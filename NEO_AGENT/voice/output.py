"""
NEO AGI System - Voice Output
Handles text-to-speech using pyttsx3 (macOS compatible)
"""

import pyttsx3
import threading


class VoiceOutput:
    def __init__(self):
        self.engine = pyttsx3.init()
        self._configure_voice()
        self._lock = threading.Lock()
        print("[VOICE-OUT] Voice output initialized.")

    def _configure_voice(self):
        """Configure a suitable voice and speaking rate for macOS."""
        voices = self.engine.getProperty("voices")

        # On macOS, prefer 'Alex' or 'Daniel' — calm, clear English voices
        preferred = ["Alex", "Daniel", "Fred"]
        selected = None
        for voice in voices:
            for name in preferred:
                if name.lower() in voice.name.lower():
                    selected = voice.id
                    break
            if selected:
                break

        if selected:
            self.engine.setProperty("voice", selected)
        elif voices:
            self.engine.setProperty("voice", voices[0].id)

        # Slightly slower than default for a calm, AI feel
        self.engine.setProperty("rate", 185)
        self.engine.setProperty("volume", 1.0)

    def speak(self, text: str):
        """Convert text to speech. Thread-safe."""
        print(f"[VOICE-OUT] Speaking: {text}")
        with self._lock:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except RuntimeError:
                # Engine busy — reinitialize
                self.engine = pyttsx3.init()
                self._configure_voice()
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"[VOICE-OUT ERROR] {e}")
