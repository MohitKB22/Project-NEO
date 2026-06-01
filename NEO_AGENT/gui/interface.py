"""
NEO AGI System - Iron Man Style GUI Interface
Uses PyQtWebEngine to render the HTML/JS HUD interface
Falls back to Tkinter if PyQt5 is not available
"""

import os
import sys
import threading
from pathlib import Path

try:
    from PyQt5.QtWidgets import QApplication, QMainWindow, QSizePolicy
    from PyQt5.QtWebEngineWidgets import QWebEngineView
    from PyQt5.QtWebChannel import QWebChannel
    from PyQt5.QtCore import QUrl, QObject, pyqtSlot, pyqtSignal, QTimer
    HAS_QT = True
except ImportError:
    HAS_QT = False

BG_DARK="#050A0E"; BG_PANEL="#0A1520"; BG_INPUT="#0D1B2A"
NEON_CYAN="#00D4FF"; NEON_GREEN="#00FF88"; NEON_AMBER="#FFAA00"
DIM_CYAN="#004D5E"; TEXT_WHITE="#C8F0FF"; TEXT_DIM="#2A4A5A"
FONT_HUD=("Courier New",10,"bold"); FONT_CHAT=("Courier New",11)
FONT_CHAT_B=("Courier New",11,"bold"); FONT_SMALL=("Courier New",9)

if HAS_QT:
    class Bridge(QObject):
        userTyped   = pyqtSignal(str)
        voiceToggle = pyqtSignal()

        def __init__(self, page):
            super().__init__()
            self.page = page

        def js(self, code):
            QTimer.singleShot(0, lambda: self.page.runJavaScript(code))

        def add_neo_message(self, text):
            safe = text.replace("\\","\\\\").replace("`","\\`").replace("'","\\'")
            self.js(f"addNeoMessage(`{safe}`)")

        def add_user_message(self, text):
            safe = text.replace("\\","\\\\").replace("`","\\`").replace("'","\\'")
            self.js(f"addUserMessage(`{safe}`)")

        def set_status(self, s):
            self.js(f"setStatus('{s}')")

        def show_activation(self, title="WAKE WORD DETECTED", sub="LISTENING FOR COMMAND..."):
            self.js(f"showActivationOverlay('{title}','{sub}')")

        def hide_activation(self):
            self.js("hideActivationOverlay()")

        def show_typing(self, show):
            self.js(f"showTyping({'true' if show else 'false'})")

        @pyqtSlot(str)
        def onUserInput(self, text):
            self.userTyped.emit(text)

        @pyqtSlot()
        def onVoiceToggle(self):
            self.voiceToggle.emit()

    class NeoGUI(QMainWindow):
        def __init__(self):
            self.app = QApplication.instance() or QApplication(sys.argv)
            super().__init__()
            self.setWindowTitle("NEO AGI SYSTEM")
            self.resize(1280, 800)
            self.setMinimumSize(900, 600)
            self.setStyleSheet("QMainWindow{background:#020c12;}")

            self.view = QWebEngineView(self)
            self.view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            self.setCentralWidget(self.view)

            self.channel = QWebChannel()
            self.bridge = Bridge(self.view.page())
            self.channel.registerObject("bridge", self.bridge)
            self.view.page().setWebChannel(self.channel)

            html_path = Path(__file__).parent / "interface_neo.html"
            if html_path.exists():
                self.view.setUrl(QUrl.fromLocalFile(str(html_path)))
            else:
                self.view.setHtml("<body style='background:#020c12;color:#00d4ff;font-family:monospace;display:flex;align-items:center;justify-content:center;height:100vh;font-size:24px;letter-spacing:6px;'>NEO LOADING...</body>")

            self._on_user_input = None
            self._on_voice_toggle = None
            self.bridge.userTyped.connect(self._handle_user_input)
            self.bridge.voiceToggle.connect(self._handle_voice_toggle)
            print("[GUI-QT] Iron Man HUD initialized.")

        def _handle_user_input(self, text):
            if self._on_user_input:
                threading.Thread(target=self._on_user_input, args=(text,), daemon=True).start()

        def _handle_voice_toggle(self):
            if self._on_voice_toggle:
                self._on_voice_toggle()

        def add_message(self, speaker, message):
            QTimer.singleShot(0, lambda: self._dispatch(speaker, message))

        def _dispatch(self, speaker, message):
            if speaker == "NEO":
                self.bridge.add_neo_message(message)
            elif speaker == "YOU":
                self.bridge.add_user_message(message)
            else:
                self.bridge.add_neo_message(f"[{speaker}] {message}")

        def set_status(self, text):
            m={"Listening...":"LISTENING","Processing...":"PROCESSING","Ready":"ONLINE",
               "Initializing...":"PROCESSING","Error - Recovering...":"ERROR"}
            QTimer.singleShot(0, lambda: self.bridge.set_status(m.get(text, text.upper()[:12])))

        def show_activation_overlay(self):
            QTimer.singleShot(0, self.bridge.show_activation)

        def hide_activation_overlay(self):
            QTimer.singleShot(0, self.bridge.hide_activation)

        def show_typing(self, show):
            QTimer.singleShot(0, lambda: self.bridge.show_typing(show))

        def set_on_user_input(self, cb): self._on_user_input = cb
        def set_on_voice_toggle(self, cb): self._on_voice_toggle = cb

        def run(self):
            self.show()
            sys.exit(self.app.exec_())

else:
    import tkinter as tk
    from tkinter import scrolledtext
    import datetime

    class NeoGUI:
        def __init__(self):
            self.root = tk.Tk()
            self.root.title("NEO AGI SYSTEM")
            self.root.geometry("1100x720")
            self.root.configure(bg=BG_DARK)
            self.root.resizable(True, True)
            self._pulse_state = True
            self._on_user_input = None
            self._on_voice_toggle = None
            self._build_ui()
            self._start_animations()
            print("[GUI-TK] Tkinter fallback initialized.")

        def _build_ui(self):
            bar = tk.Frame(self.root, bg=BG_PANEL, pady=6)
            bar.pack(fill=tk.X)
            self.pulse = tk.Label(bar, text="◉", fg=NEON_GREEN, bg=BG_PANEL, font=("Courier New",14))
            self.pulse.pack(side=tk.LEFT, padx=(16,8))
            tk.Label(bar, text="NEO AGI SYSTEM", fg=NEON_CYAN, bg=BG_PANEL, font=("Courier New",20,"bold")).pack(side=tk.LEFT)
            tk.Label(bar, text="v2.0 // NEURAL CORE ONLINE", fg=DIM_CYAN, bg=BG_PANEL, font=FONT_SMALL).pack(side=tk.LEFT, padx=12)
            self.status_lbl = tk.Label(bar, text="● ONLINE", fg=NEON_GREEN, bg=BG_PANEL, font=FONT_HUD)
            self.status_lbl.pack(side=tk.RIGHT, padx=16)
            tk.Frame(self.root, height=1, bg=DIM_CYAN).pack(fill=tk.X)

            main = tk.Frame(self.root, bg=BG_DARK)
            main.pack(fill=tk.BOTH, expand=True)

            sidebar = tk.Frame(main, bg=BG_PANEL, width=180)
            sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(8,0), pady=8)
            sidebar.pack_propagate(False)
            tk.Label(sidebar, text="QUICK COMMANDS", fg=DIM_CYAN, bg=BG_PANEL, font=FONT_SMALL).pack(pady=(12,4))
            for label, cmd in [("Time","What time is it?"),("Date","Today's date?"),
                                ("YouTube","Open YouTube"),("Terminal","Open Terminal"),
                                ("Calculator","Open Calculator"),("What can you do?","What can you do?")]:
                tk.Button(sidebar, text=f"▸ {label}", fg=NEON_CYAN, bg=BG_PANEL, font=FONT_SMALL,
                          bd=0, cursor="hand2", activebackground=BG_PANEL, activeforeground=NEON_GREEN,
                          command=lambda c=cmd: self._quick(c)).pack(fill=tk.X, padx=8, pady=2)

            chat_frame = tk.Frame(main, bg=BG_DARK)
            chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
            self.chat = scrolledtext.ScrolledText(chat_frame, bg=BG_INPUT, fg=TEXT_WHITE,
                font=FONT_CHAT, wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT,
                bd=0, padx=14, pady=12, insertbackground=NEON_CYAN)
            self.chat.pack(fill=tk.BOTH, expand=True)
            self.chat.tag_config("neo",  foreground=NEON_CYAN,  font=FONT_CHAT_B)
            self.chat.tag_config("user", foreground=NEON_GREEN, font=FONT_CHAT_B)
            self.chat.tag_config("sys",  foreground=NEON_AMBER, font=FONT_CHAT_B)
            self.chat.tag_config("body", foreground=TEXT_WHITE, font=FONT_CHAT)
            self.chat.tag_config("dim",  foreground=TEXT_DIM,   font=FONT_SMALL)

            tk.Frame(self.root, height=1, bg=DIM_CYAN).pack(fill=tk.X)
            inp = tk.Frame(self.root, bg=BG_PANEL, pady=10)
            inp.pack(fill=tk.X, padx=8)
            tk.Label(inp, text="INPUT ▸", fg=DIM_CYAN, bg=BG_PANEL, font=FONT_HUD).pack(side=tk.LEFT, padx=(8,4))
            self.entry = tk.Entry(inp, bg=BG_INPUT, fg=TEXT_WHITE, font=FONT_CHAT, bd=0,
                                  insertbackground=NEON_CYAN, relief=tk.FLAT)
            self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
            self.entry.bind("<Return>", lambda e: self._send())
            for txt, fn in [("◉ VOICE", self._voice), ("SEND ▸", self._send), ("CLEAR", self._clear)]:
                tk.Button(inp, text=txt, fg=NEON_CYAN, bg=BG_DARK, font=FONT_HUD,
                          bd=1, relief=tk.FLAT, padx=10, cursor="hand2",
                          command=fn).pack(side=tk.LEFT, padx=4)
            tk.Frame(self.root, height=2, bg=NEON_CYAN).pack(fill=tk.X, side=tk.BOTTOM)

        def _send(self):
            text = self.entry.get().strip()
            if not text: return
            self.entry.delete(0, tk.END)
            if self._on_user_input:
                threading.Thread(target=self._on_user_input, args=(text,), daemon=True).start()

        def _voice(self):
            if self._on_voice_toggle: self._on_voice_toggle()

        def _clear(self):
            self.chat.configure(state=tk.NORMAL)
            self.chat.delete(1.0, tk.END)
            self.chat.configure(state=tk.DISABLED)

        def _quick(self, cmd):
            self.entry.delete(0, tk.END)
            self.entry.insert(0, cmd)
            self._send()

        def add_message(self, speaker, message):
            self.root.after(0, self._append, speaker, message)

        def _append(self, speaker, message):
            self.chat.configure(state=tk.NORMAL)
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            self.chat.insert(tk.END, f"\n[{ts}]  ", "dim")
            if speaker == "NEO":   self.chat.insert(tk.END, "◈ NEO  »  ", "neo")
            elif speaker == "YOU": self.chat.insert(tk.END, "▶ YOU  »  ", "user")
            else:                  self.chat.insert(tk.END, f"⚙ {speaker}  »  ", "sys")
            self.chat.insert(tk.END, message + "\n", "body")
            self.chat.configure(state=tk.DISABLED)
            self.chat.see(tk.END)

        def set_status(self, text):
            c = {"Listening...":NEON_GREEN,"Processing...":NEON_AMBER,"Ready":NEON_CYAN,
                 "Initializing...":NEON_AMBER,"Error - Recovering...":"#FF3344"}
            color = c.get(text, NEON_CYAN)
            self.root.after(0, lambda: self.status_lbl.configure(text=f"● {text}", fg=color))

        def show_typing(self, show): pass
        def set_on_user_input(self, cb): self._on_user_input = cb
        def set_on_voice_toggle(self, cb): self._on_voice_toggle = cb

        def _start_animations(self): self._pulse_anim()
        def _pulse_anim(self):
            self.pulse.configure(fg=NEON_GREEN if self._pulse_state else DIM_CYAN)
            self._pulse_state = not self._pulse_state
            self.root.after(600, self._pulse_anim)

        def run(self): self.root.mainloop()
