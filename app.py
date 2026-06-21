import streamlit as st
import sys
import os
import io
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_NAME, APP_VERSION, GROQ_API_KEY
from core import (
    CommandParser,
    YouTubeHandler,
    WebHandler,
    SystemHandler,
    AIChatHandler,
    MemoryHandler,
    CommandListHandler,
)
from core.command_parser import Intent


def transcribe_audio(audio_bytes):
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = "recording.wav"
        transcription = client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3",
        )
        return transcription.text
    except Exception as e:
        st.error(f"Voice recognition error: {e}")
        return None


def speak_response(text):
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang='en')
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            st.audio(fp.name, autoplay=True)
    except Exception:
        pass


st.set_page_config(
    page_title=APP_NAME,
    page_icon="",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
    .stApp {
        background: linear-gradient(135deg, #0E1117 0%, #1A1A2E 100%);
    }

    .main-header {
        text-align: center;
        padding: 1rem 0;
        border-bottom: 1px solid #00D4FF33;
        margin-bottom: 1rem;
    }

    .main-header h1 {
        color: #00D4FF;
        font-family: monospace;
        font-size: 2.5rem;
        margin: 0;
        text-shadow: 0 0 20px #00D4FF44;
    }

    .main-header p {
        color: #888;
        font-family: monospace;
        font-size: 0.9rem;
        margin: 0.5rem 0 0 0;
    }

    .stChatMessage {
        border-radius: 10px;
    }

    [data-testid="stChatMessage"][aria-label="user"] {
        background: linear-gradient(135deg, #1a1a3e 0%, #1a1a2e 100%);
        border-left: 3px solid #00D4FF;
    }

    [data-testid="stChatMessage"][aria-label="assistant"] {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 100%);
        border-left: 3px solid #00ff88;
    }

    .command-tag {
        display: inline-block;
        background: #00D4FF22;
        color: #00D4FF;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-family: monospace;
        margin-bottom: 4px;
    }

    .stTextInput > div > div > input {
        font-family: monospace;
        background: #1A1A2E;
        border: 1px solid #00D4FF44;
        color: white;
    }

    .stTextInput > div > div > input:focus {
        border-color: #00D4FF;
        box-shadow: 0 0 10px #00D4FF33;
    }

    .sidebar-content {
        font-family: monospace;
    }

    .help-item {
        background: #1A1A2E;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.3rem 0;
        border-left: 2px solid #00D4FF;
        font-family: monospace;
        font-size: 0.85rem;
    }
</style>
"""


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "parser" not in st.session_state:
        st.session_state.parser = CommandParser()
    if "youtube" not in st.session_state:
        st.session_state.youtube = YouTubeHandler()
    if "web" not in st.session_state:
        st.session_state.web = WebHandler()
    if "system" not in st.session_state:
        st.session_state.system = SystemHandler()
    if "ai_chat" not in st.session_state:
        st.session_state.ai_chat = AIChatHandler()
    if "memory" not in st.session_state:
        st.session_state.memory = MemoryHandler()
    if "commands" not in st.session_state:
        st.session_state.commands = CommandListHandler()


def process_command(user_input: str) -> str:
    parser = st.session_state.parser
    intent, query = parser.parse(user_input)

    if intent == Intent.YOUTUBE:
        search_term = parser.extract_search_term(query) if query else user_input
        return st.session_state.youtube.search_and_play(search_term)

    elif intent == Intent.WEB_OPEN:
        return st.session_state.web.open_website(query)

    elif intent == Intent.WEB_SEARCH:
        return st.session_state.web.google_search(query)

    elif intent == Intent.TIME:
        return st.session_state.system.get_time()

    elif intent == Intent.DATE:
        return st.session_state.system.get_date()

    elif intent == Intent.SYSTEM_INFO:
        return st.session_state.system.get_system_info()

    elif intent == Intent.MEMORY_SAVE:
        return st.session_state.memory.save_fact(query)

    elif intent == Intent.MEMORY_RECALL:
        if "what do you know about me" in user_input.lower():
            return st.session_state.memory.recall_facts()
        return st.session_state.memory.search_memory(query)

    elif intent == Intent.COMMANDS:
        return st.session_state.commands.get_commands()

    elif intent == Intent.AI_CHAT:
        history = st.session_state.memory.get_conversation_history()
        response = st.session_state.ai_chat.chat(user_input, history)
        st.session_state.memory.save_conversation(user_input, response)
        return response

    return st.session_state.ai_chat.chat(user_input)


def render_sidebar():
    with st.sidebar:
        st.markdown(f"### {APP_NAME}")
        st.markdown(f"*v{APP_VERSION}*")
        st.markdown("---")

        st.markdown("### Quick Commands")
        st.code(
            """play [song name]
open [website]
search [query]
what time is it
what's the date
system info
remember [fact]
what do I like""",
            language=None,
        )

        st.markdown("---")
        st.markdown("### Supported Sites")
        st.markdown(
            """- YouTube, Google, GitHub
- Spotify, Netflix, Reddit
- Twitter/X, Instagram
- Stack Overflow, Wikipedia
- Discord, Notion, ChatGPT"""
        )

        st.markdown("---")
        st.markdown("### AI Chat")
        st.markdown(
            "For AI responses, add your free Groq API key to `.env` file."
        )
        st.markdown("[Get free API key](https://console.groq.com)")

        st.markdown("---")
        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        if st.button("Clear Memory", use_container_width=True):
            st.session_state.memory.clear_memory()
            st.success("Memory cleared!")
            st.rerun()


def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    init_session_state()
    render_sidebar()

    st.markdown(
        f"""
    <div class="main-header">
        <h1>{APP_NAME}</h1>
        <p>Advanced Reasoning & Intelligent Digital Assistant</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Type a command..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                response = process_command(prompt)
            st.markdown(response)
            speak_response(response)

        st.session_state.messages.append(
            {"role": "assistant", "content": response}
        )

    st.markdown("---")
    st.markdown("### 🎤 Or talk to me:")
    audio = st.audio_input("Record your voice")
    if audio:
        with st.spinner("Listening..."):
            audio_bytes = audio.getvalue()
            transcribed = transcribe_audio(audio_bytes)
            if transcribed:
                st.session_state.messages.append({"role": "user", "content": transcribed})
                with st.chat_message("user"):
                    st.markdown(f"🎤 {transcribed}")

                with st.chat_message("assistant"):
                    with st.spinner("Processing..."):
                        response = process_command(transcribed)
                    st.markdown(response)
                    speak_response(response)

                st.session_state.messages.append(
                    {"role": "assistant", "content": response}
                )


if __name__ == "__main__":
    main()
