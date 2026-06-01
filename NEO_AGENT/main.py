"""
NEO AGI System - Main Controller (macOS)
Entry point — wires all modules together.
"""

import threading
import time
import sys

from voice.input   import VoiceInput
from voice.output  import VoiceOutput
from core.neo_brain import NeoBrain
from modules.memory import Memory
from system.commands import SystemCommands
from gui.interface   import NeoGUI


def main():
    print("=" * 55)
    print("   NEO AGI SYSTEM  —  Initializing...")
    print("=" * 55)

    memory   = Memory()
    brain    = NeoBrain(memory)
    voice_in = VoiceInput()
    voice_out= VoiceOutput()
    sys_cmd  = SystemCommands()
    gui      = NeoGUI()

    # ── Wire GUI input callback (typed or spoken via web UI) ──────────
    def handle_user_input(text: str):
        """Called when user sends a message through the GUI."""
        print(f"[USER] {text}")
        gui.add_message("YOU", text)
        gui.set_status("Processing...")

        # System command check first
        sys_response = sys_cmd.execute(text)
        if sys_response:
            print(f"[NEO] {sys_response}")
            gui.add_message("NEO", sys_response)
            voice_out.speak(sys_response)
            memory.save(text, sys_response)
        else:
            gui.show_typing(True)
            ai_response = brain.think(text)
            gui.show_typing(False)
            print(f"[NEO] {ai_response}")
            gui.add_message("NEO", ai_response)
            voice_out.speak(ai_response)
            memory.save(text, ai_response)

        gui.set_status("Ready")

    gui.set_on_user_input(handle_user_input)

    # ── Wire voice toggle (button in GUI) ─────────────────────────────
    def handle_voice_toggle():
        """Triggered when user presses VOICE button in web UI — fall
        back to Python speech recognition (the web UI also has its own
        browser SpeechRecognition; this handles the Python-side path)."""
        def _listen_thread():
            gui.set_status("Listening...")
            if hasattr(gui, 'show_activation_overlay'):
                gui.show_activation_overlay()
            command = voice_in.listen()
            if hasattr(gui, 'hide_activation_overlay'):
                gui.hide_activation_overlay()
            if command:
                handle_user_input(command)
            else:
                gui.add_message("NEO", "I didn't catch that. Please try again.")
                gui.set_status("Ready")

        threading.Thread(target=_listen_thread, daemon=True).start()

    gui.set_on_voice_toggle(handle_voice_toggle)

    # ── Background wake-word listener ─────────────────────────────────
    def run_wake_word_loop():
        """Listens for 'Hey Neo' independently of the GUI input."""
        time.sleep(2.0)  # Let GUI settle

        gui.add_message("NEO",
            "NEO AGI System is online. Say 'Hey Neo' to activate, "
            "or type your command below.")
        voice_out.speak("NEO AGI System is online. Say Hey Neo to activate.")
        gui.set_status("Ready")

        while True:
            try:
                print("\n[NEO] Waiting for wake word 'Hey Neo'...")
                wake = voice_in.listen_for_wake_word()

                if wake:
                    gui.add_message("NEO", "I am ready. How can I assist you?")
                    voice_out.speak("I am ready. How can I assist you?")
                    gui.set_status("Listening...")

                    if hasattr(gui, 'show_activation_overlay'):
                        gui.show_activation_overlay()

                    command = voice_in.listen()

                    if hasattr(gui, 'hide_activation_overlay'):
                        gui.hide_activation_overlay()

                    if command:
                        handle_user_input(command)
                    else:
                        gui.add_message("NEO", "I didn't catch that. Please try again.")
                        gui.set_status("Ready")

            except KeyboardInterrupt:
                print("\n[NEO] Shutting down...")
                gui.add_message("NEO", "Shutting down. Goodbye!")
                break
            except Exception as e:
                print(f"[ERROR] {e}")
                gui.set_status("Error - Recovering...")
                time.sleep(1)
                gui.set_status("Ready")

    wake_thread = threading.Thread(target=run_wake_word_loop, daemon=True)
    wake_thread.start()

    # ── GUI main loop (must be on main thread) ────────────────────────
    gui.run()


if __name__ == "__main__":
    main()
