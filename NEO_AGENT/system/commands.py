"""
NEO AGI System - System Commands
Handles OS-level actions. macOS version using 'open' and AppleScript.
"""

import subprocess
import webbrowser
import os


class SystemCommands:
    def __init__(self):
        print("[SYS-CMD] System commands module initialized (macOS).")

    def execute(self, command: str) -> str | None:
        """
        Match voice command to a system action.
        Returns a response string if a command was matched, else None.
        """
        cmd = command.lower()

        # ── Web shortcuts ──────────────────────────────────────────────
        if "open youtube" in cmd or "youtube" in cmd:
            webbrowser.open("https://www.youtube.com")
            return "Opening YouTube for you."

        if "open google" in cmd or "search google" in cmd:
            webbrowser.open("https://www.google.com")
            return "Opening Google."

        if "open github" in cmd or "github" in cmd:
            webbrowser.open("https://www.github.com")
            return "Opening GitHub."

        if "open spotify" in cmd or "spotify" in cmd:
            self._open_app("Spotify")
            return "Opening Spotify."

        # ── macOS App openers ──────────────────────────────────────────
        if "open notepad" in cmd or "open notes" in cmd or "open textedit" in cmd:
            self._open_app("TextEdit")
            return "Opening TextEdit."

        if "open calculator" in cmd or "calculator" in cmd:
            self._open_app("Calculator")
            return "Opening Calculator."

        if "open terminal" in cmd or "terminal" in cmd:
            self._open_app("Terminal")
            return "Opening Terminal."

        if "open finder" in cmd or "finder" in cmd:
            self._open_app("Finder")
            return "Opening Finder."

        if "open safari" in cmd or "safari" in cmd:
            self._open_app("Safari")
            return "Opening Safari."

        if "open vs code" in cmd or "vs code" in cmd or "vscode" in cmd:
            self._open_app("Visual Studio Code")
            return "Opening VS Code."

        # ── System controls ────────────────────────────────────────────
        if "take screenshot" in cmd or "screenshot" in cmd:
            subprocess.Popen(["screencapture", "-i", os.path.expanduser("~/Desktop/neo_screenshot.png")])
            return "Taking a screenshot. It will be saved to your Desktop."

        if "increase volume" in cmd or "volume up" in cmd:
            self._set_volume(80)
            return "Volume increased."

        if "decrease volume" in cmd or "volume down" in cmd or "lower volume" in cmd:
            self._set_volume(30)
            return "Volume decreased."

        if "mute" in cmd or "silence" in cmd:
            self._set_volume(0)
            return "System muted."

        if "lock screen" in cmd or "lock computer" in cmd:
            subprocess.Popen([
                "osascript", "-e",
                'tell application "System Events" to keystroke "q" using {command down, control down}'
            ])
            return "Locking the screen."

        if "sleep" in cmd and "mac" in cmd or "sleep computer" in cmd:
            subprocess.Popen(["pmset", "sleepnow"])
            return "Putting Mac to sleep."

        if "shutdown" in cmd or "shut down" in cmd or "power off" in cmd:
            subprocess.Popen(["osascript", "-e", 'tell app "System Events" to shut down'])
            return "Initiating system shutdown."

        if "restart" in cmd or "reboot" in cmd:
            subprocess.Popen(["osascript", "-e", 'tell app "System Events" to restart'])
            return "Restarting the system."

        # ── What time / date ───────────────────────────────────────────
        if "what time" in cmd or "current time" in cmd:
            from datetime import datetime
            now = datetime.now().strftime("%I:%M %p")
            return f"The current time is {now}."

        if "what date" in cmd or "today's date" in cmd or "what day" in cmd:
            from datetime import datetime
            today = datetime.now().strftime("%A, %B %d, %Y")
            return f"Today is {today}."

        # No system command matched — pass to AI
        return None

    def _open_app(self, app_name: str):
        """Open a macOS application by name."""
        try:
            subprocess.Popen(["open", "-a", app_name])
        except Exception as e:
            print(f"[SYS-CMD ERROR] Could not open {app_name}: {e}")

    def _set_volume(self, level: int):
        """Set system volume using AppleScript (0–100)."""
        applescript = f"set volume output volume {level}"
        subprocess.Popen(["osascript", "-e", applescript])
