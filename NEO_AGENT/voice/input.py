"""
NEO AGI System - Voice Input
Handles microphone input and speech recognition (macOS compatible)
"""

import speech_recognition as sr


class VoiceInput:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.wake_word = "hey neo"

        # Tune for macOS microphone sensitivity
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        print("[VOICE-IN] Voice input initialized.")

    def listen(self, timeout: int = 8, phrase_limit: int = 10) -> str | None:
        """Listen for a voice command and return recognized text."""
        with sr.Microphone() as source:
            print("[VOICE-IN] Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("[VOICE-IN] Listening for command...")
            try:
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_limit
                )
                text = self.recognizer.recognize_google(audio)
                print(f"[VOICE-IN] Heard: {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                print("[VOICE-IN] Listening timed out.")
                return None
            except sr.UnknownValueError:
                print("[VOICE-IN] Could not understand audio.")
                return None
            except sr.RequestError as e:
                print(f"[VOICE-IN] Recognition service error: {e}")
                return None

    def listen_for_wake_word(self) -> bool:
        """
        Continuously listen for the wake word 'Hey Neo'.
        Returns True when detected.
        """
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
            print("[VOICE-IN] Waiting for 'Hey Neo'...")
            try:
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=4)
                text = self.recognizer.recognize_google(audio).lower()
                print(f"[VOICE-IN] Wake check heard: {text}")
                if self.wake_word in text:
                    print("[VOICE-IN] Wake word detected!")
                    return True
                return False
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                return False
            except sr.RequestError as e:
                print(f"[VOICE-IN] Service error: {e}")
                return False
