# 🧠 Neutrino — AI-Powered Screen Overlay

> An invisible, always-on-top overlay that silently analyzes your screen or clipboard and gives instant AI-powered answers using **Google Gemini** and **OpenAI GPT-4o**.

---

## ✨ Features

- 🖥️ **Always-on-top, frameless overlay** — stays over every window
- 🕵️ **Hidden from screen capture** — invisible to OBS, screen share, etc. (Windows only)
- 📸 **Full-screen capture** — grabs your entire screen on demand
- 📋 **Clipboard image support** — analyzes images you copy (`Ctrl+V` trigger)
- 🤖 **Dual AI support** — Google Gemini and OpenAI GPT-4o
- 🔁 **Auto-fallback** — if Gemini fails, falls back to ChatGPT automatically
- ⌨️ **Hotkey-driven** — fully controllable via keyboard and mouse

---

## 🚀 Hotkeys

| Hotkey | Action |
|---|---|
| `Alt + V` | Capture screen → analyze with **Gemini** |
| `Alt + C` | Capture screen → analyze with **ChatGPT** |
| `Ctrl + V` | If clipboard contains an image → analyze with **Gemini** |
| `Middle Mouse Button` | Capture screen → analyze with default AI (Gemini → ChatGPT fallback) |

---

## 🛠️ Setup & Installation

### Prerequisites

- Python 3.9+
- Windows OS (screen-capture hiding is Windows-only; other features work cross-platform)

### 1. Clone the repository

```bash
git clone https://github.com/Abhi-0888/Neutrino.git
cd Neutrino
```

### 2. Install dependencies

```bash
pip install pillow google-generativeai openai keyboard pynput pyperclip
```

### 3. Add your API keys

Open `main.py` and fill in your API keys:

```python
GEMINI_API_KEY = "your_gemini_api_key_here"
OPENAI_API_KEY = "your_openai_api_key_here"
```

> **Get your keys:**
> - Gemini: [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
> - OpenAI: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

### 4. Run the app

```bash
python main.py
```

---

## 🧩 How It Works

1. The app launches an invisible, always-on-top window positioned at the **bottom-right** of your screen.
2. It disguises itself as a "Activate Windows" watermark so it blends in naturally.
3. When a hotkey is triggered, it:
   - Captures the full screen (or reads image from clipboard)
   - Sends it to the selected AI model
   - Displays the AI's answer in the overlay for **5 seconds**
4. The overlay is **excluded from screen capture** using Windows API (`SetWindowDisplayAffinity`), making it undetectable in recordings or screen shares.

---

## 🏗️ Project Structure

```
Neutrino/
├── main.py        # Core application — overlay UI + hotkeys + AI integration
└── README.md      # Project documentation
```

---

## 🤖 AI Models Used

| Model | Provider | Used For |
|---|---|---|
| `gemini-2.5-flash-preview` | Google Gemini | Default + `Alt+V` trigger |
| `gpt-4o` | OpenAI | `Alt+C` trigger + Gemini fallback |

---

## ⚙️ Configuration

All configuration is at the top of `main.py`:

```python
GEMINI_API_KEY = "..."   # Your Google Gemini API key
OPENAI_API_KEY = "..."   # Your OpenAI API key
```

The overlay window:
- **Size:** 250×80 px
- **Position:** Bottom-right corner (20px margin)
- **Answer display duration:** 5 seconds

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `tkinter` | GUI overlay window |
| `Pillow` | Screen capture & image processing |
| `google-generativeai` | Gemini API client |
| `openai` | OpenAI GPT-4o API client |
| `keyboard` | Global hotkey listener |
| `pynput` | Mouse event listener (middle-click) |
| `pyperclip` | Clipboard utilities |

---

## ⚠️ Disclaimer

This tool is built for **educational and research purposes**. Use responsibly and in accordance with the terms of service of Google and OpenAI. The screen-capture evasion feature is demonstrated as a proof of concept.

---

## 📄 License

MIT License © 2025 [Abhi-0888](https://github.com/Abhi-0888)
