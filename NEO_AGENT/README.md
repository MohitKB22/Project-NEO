# NEO AGI SYSTEM 🤖

A futuristic AI voice assistant for macOS with a neon-styled GUI, wake-word detection, system command execution, and GPT-powered responses.

---

## 📁 Project Structure

```
NEO AGENT/
├── main.py                  ← Entry point
├── requirements.txt         ← Python dependencies
├── README.md
│
├── core/
│   ├── __init__.py
│   └── neo_brain.py         ← OpenAI GPT brain (processes AI responses)
│
├── voice/
│   ├── __init__.py
│   ├── input.py             ← Microphone + speech recognition + wake word
│   └── output.py            ← Text-to-speech (pyttsx3)
│
├── modules/
│   ├── __init__.py
│   └── memory.py            ← Conversation history (rolling buffer)
│
├── system/
│   ├── __init__.py
│   └── commands.py          ← macOS system commands (open apps, volume, etc.)
│
└── gui/
    ├── __init__.py
    └── interface.py         ← Tkinter dark-theme futuristic GUI
```

> ⚠️ **Important:** All files must be inside their respective subdirectory packages. Running files directly (e.g. `python3 main.py` from inside `core/`) will cause `ModuleNotFoundError`. Always run from the project root — see [Running](#-running) below.

---

## ✅ Requirements

- **macOS** (uses `osascript`, `screencapture`, `pmset`, `open -a`)
- **Python 3.10+** (uses `str | None` union syntax)
- **Microphone** access enabled in System Preferences → Privacy & Security
- **OpenAI API key**
- **Internet connection** (for Google Speech Recognition + OpenAI API)

---

## ⚙️ Installation

### 1. Clone / place the project

Make sure the full folder structure exists as shown above — all `__init__.py` files must be present.

### 2. Create a virtual environment (recommended)

```bash
cd "NEO AGENT"
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **PyAudio note:** If `pip install pyaudio` fails on macOS, run:
> ```bash
> brew install portaudio
> pip install pyaudio
> ```

### 4. Set your OpenAI API key

Export the key as an environment variable (never hardcode it):

```bash
export NEO_API_KEY="sk-..."
```

To make it permanent, add the line above to your `~/.zshrc` or `~/.bash_profile`.

---

## ▶️ Running

Always run from the **project root directory**:

```bash
cd "/path/to/NEO AGENT"
python3 main.py
```

❌ Do **not** run as:
```bash
python3 core/neo_brain.py     # ImportError — wrong working directory
cd core && python3 neo_brain.py  # Same issue
```

---

## 🎙️ How to Use

1. Launch the app — the GUI window will open and NEO will speak an intro message.
2. Say **"Hey Neo"** to activate the assistant.
3. NEO will confirm it's listening — then speak your command or question.
4. NEO will respond via voice and display the message in the GUI.

---

## 🗣️ Supported Voice Commands

### System / Apps
| Say...                          | Action                        |
|---------------------------------|-------------------------------|
| "Open YouTube"                  | Opens youtube.com             |
| "Open Google"                   | Opens google.com              |
| "Open GitHub"                   | Opens github.com              |
| "Open Spotify"                  | Launches Spotify app          |
| "Open Terminal"                 | Opens Terminal.app            |
| "Open Finder"                   | Opens Finder                  |
| "Open Calculator"               | Opens Calculator              |
| "Open Notes" / "Open TextEdit"  | Opens TextEdit                |
| "Open VS Code"                  | Opens Visual Studio Code      |
| "Open Safari"                   | Opens Safari                  |

### System Controls
| Say...                          | Action                        |
|---------------------------------|-------------------------------|
| "Take screenshot"               | Saves screenshot to Desktop   |
| "Increase volume" / "Volume up" | Sets volume to 80%            |
| "Decrease volume" / "Volume down"| Sets volume to 30%           |
| "Mute" / "Silence"              | Mutes system audio            |
| "Lock screen"                   | Locks the Mac                 |
| "Sleep computer"                | Puts Mac to sleep             |
| "Shutdown" / "Power off"        | Shuts down the system         |
| "Restart" / "Reboot"            | Restarts the system           |

### Time & Date
| Say...                          | Action                        |
|---------------------------------|-------------------------------|
| "What time is it"               | Speaks current time           |
| "What's today's date"           | Speaks today's date           |

### AI Questions
Any command not matched above is sent to **OpenAI GPT-3.5-turbo** for an intelligent response.

---

## 🧠 Architecture

```
Wake Word Detected
       ↓
  VoiceInput.listen()
       ↓
  SystemCommands.execute()  ──→  matched?  ──→  speak + save to Memory
       ↓ (not matched)
  NeoBrain.think()          ──→  GPT response  ──→  speak + save to Memory
       ↓
  NeoGUI.add_message()      ──→  display in chat window
```

**Memory** keeps a rolling buffer of the last 20 exchanges. The last 5 are sent as context to GPT with every new request, giving NEO short-term conversational memory.

---

## 🔧 Configuration

| Setting              | Location               | Default           |
|----------------------|------------------------|-------------------|
| OpenAI model         | `core/neo_brain.py`    | `gpt-3.5-turbo`   |
| Max GPT tokens       | `core/neo_brain.py`    | `300`             |
| Memory buffer size   | `modules/memory.py`    | `20 entries`      |
| Wake word            | `voice/input.py`       | `"hey neo"`       |
| TTS voice (macOS)    | `voice/output.py`      | Alex / Daniel     |
| TTS speaking rate    | `voice/output.py`      | `185 wpm`         |
| Listen timeout       | `voice/input.py`       | `8 seconds`       |

---

## 🐛 Common Errors & Fixes

### `ModuleNotFoundError: No module named 'modules'`
You are running `main.py` from the wrong directory or the package folders are missing `__init__.py` files.

**Fix:**
```bash
# Make sure you're in the project root
cd "/path/to/NEO AGENT"

# Verify all __init__.py files exist
ls core/__init__.py voice/__init__.py modules/__init__.py system/__init__.py gui/__init__.py

# Then run
python3 main.py
```

### `PyAudio` install failure
```bash
brew install portaudio
pip install pyaudio
```

### `speech_recognition` fails / no internet
Google Speech Recognition requires an internet connection. For offline recognition, replace `recognize_google` in `voice/input.py` with `recognize_sphinx` (requires `pocketsphinx`).

### OpenAI `AuthenticationError`
Your API key is missing or invalid.
```bash
export NEO_API_KEY="sk-your-real-key-here"
```

### TTS / pyttsx3 crash on macOS Ventura+
```bash
pip install --upgrade pyttsx3 pyobjc-framework-Cocoa
```

---

## 📦 Dependencies

| Package            | Purpose                          |
|--------------------|----------------------------------|
| `speechrecognition`| Microphone input & STT           |
| `pyaudio`          | Audio stream for microphone      |
| `pyttsx3`          | Offline text-to-speech (macOS)   |
| `openai`           | GPT-3.5-turbo API calls          |
| `pyobjc-framework-Cocoa` | macOS Tkinter compatibility |

---

## 🛠️ Extending NEO

**Add a new voice command** — edit `system/commands.py`:
```python
if "open notion" in cmd:
    self._open_app("Notion")
    return "Opening Notion."
```

**Change the AI model** — edit `core/neo_brain.py`:
```python
self.model = "gpt-4o"   # upgrade to GPT-4o
```

**Change the wake word** — edit `voice/input.py`:
```python
self.wake_word = "hey jarvis"
```

---

## 📄 License

MIT — free to use, modify, and distribute.
