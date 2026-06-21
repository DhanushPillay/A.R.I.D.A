# A.R.I.D.A

**Advanced Reasoning & Intelligent Digital Assistant**

A personal AI assistant with text/voice chat, YouTube playback, web browsing, system info, AI reasoning, and persistent memory.

## Features

- **AI Chat** - Dual model support (reasoning + fast) via Groq API
- **Voice Input** - Talk to A.R.I.D.A using your microphone
- **Voice Output** - A.R.I.D.A speaks responses back to you
- **YouTube** - Search and play videos hands-free
- **Web Browsing** - Open websites and search Google
- **System Info** - Check time, date, and hardware stats
- **Memory** - Persistent facts and conversation history

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Get a free Groq API key at [console.groq.com](https://console.groq.com)

3. Create `.env` file:
   ```
   GROQ_API_KEY=your_key_here
   ```

4. Run:
   ```bash
   streamlit run app.py
   ```

## Commands

| Command | Description |
|---------|-------------|
| `play [song]` | Play on YouTube |
| `open [site]` | Open website |
| `search [query]` | Google search |
| `what time is it` | Current time |
| `what's the date` | Today's date |
| `system info` | Hardware stats |
| `remember [fact]` | Save to memory |
| `what do I like` | Recall memories |

## Tech Stack

- **Frontend:** Streamlit
- **LLM:** Groq (GPT-OSS 120B + Llama 3.3 70B)
- **STT:** Groq Whisper
- **TTS:** gTTS (Google Text-to-Speech)
- **Memory:** JSON file storage
