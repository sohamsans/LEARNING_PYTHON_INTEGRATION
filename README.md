# JARVIS - Local AI Assistant

A powerful, locally-hosted voice assistant that controls your PC, remembers your conversations, and respects your privacy. Built with Python, Ollama, and customized for Windows.

## 🌟 Features

*   **Hybrid Interface:** Interact via **Voice** or **Text** Chat.
*   **Offline Intelligence:** Uses local LLMs (Llama 3, DeepSeek) via Ollama.
*   **Computer Control:** Open apps, play Spotify, control volume, and media playback.
*   **Vision Capabilities:** Can "see" your screen and describe it (requires `moondream` model).
*   **Long-Term Memory:** Remembers context and user details across sessions.
*   **Interruptible:** Click "STOP" or say "Stop" to cut him off mid-sentence.
*   **Customizable:** Easy configuration for wake words, models, and voices.

## 🛠️ Prerequisites

1.  **Python 3.10+**: [Download Here](https://www.python.org/downloads/)
2.  **Ollama**: [Download Here](https://ollama.com/)
    *   Once installed, run these commands in your terminal to pull the required models:
        ```bash
        ollama pull llama3.2
        ollama pull deepseek-r1
        ollama pull moondream
        ```
3.  **FFmpeg** (Optional but recommended for audio processing): [Guide](https://www.wikihow.com/Install-FFmpeg-on-Windows)

## 🚀 Installation

1.  **Clone/Download** this repository.
2.  **Run the Setup Script** (Windows):
    *   Double-click `setup.bat`.
    *   *Alternatively*, open a terminal and run:
        ```bash
        pip install -r requirements.txt
        ```

## ⚙️ Configuration

Open `config.py` in a text editor to change:

*   `WAKE_WORD`: The phrase that triggers voice listening (default: "jarvis").
*   `VOICE`: The text-to-speech voice (e.g., `en-GB-RyanNeural`).
*   `FAST_MODEL`: The model used for simple commands.
*   `SMART_MODEL`: The model used for complex thinking.
*   `MIC_INDEX`: If Jarvis can't hear you, change this index to match your microphone.

## 🎮 How to Run

1.  **Double-click `run.bat`** (if created) or run:
    ```bash
    python main.py
    ```
2.  **Voice Mode:** Say "Jarvis" (or your wake word) followed by a command.
3.  **Text Mode:** Type in the box and press Enter.

## 🗣️ Commands Example

*   "Open Spotify and play heavy metal."
*   "Take a screenshot and tell me what you see."
*   "Set volume to 50 percent."
*   "Type 'Hello World' for me."
*   "Stop!" (stops audio)

## 🔧 Troubleshooting

*   **"Brain offline"**: Ensure Ollama is running in the background (`ollama serve`).
*   **Microphone issues**: Run `python mic_check.py` (if available) or check `config.py` to adjust `MIC_INDEX`.
*   **Crash on startup**: Ensure you installed the requirements (`pip install -r requirements.txt`).
