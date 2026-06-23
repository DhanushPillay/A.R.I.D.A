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
from chat_component import chat_component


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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

.stApp {
    background: #0a0a0f !important;
    font-family: 'Inter', sans-serif !important;
}

/* Hide Streamlit defaults */
#MainMenu, header, footer { display: none !important; }
div[data-testid="stToolbar"] { display: none !important; }
div[data-testid="stDecoration"] { display: none !important; }
div[data-testid="stStatusWidget"] { display: none !important; }
div[data-testid="stBottomBlockContainer"] { display: none !important; }

/* Full height app */
.block-container {
    padding-top: 0 !important;
    padding-bottom: 0 !important;
    max-width: 100% !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c0f14, #08090d) !important;
    border-right: 1px solid rgba(255,255,255,0.05) !important;
}
section[data-testid="stSidebar"] h3 {
    color: #00D4FF !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}
section[data-testid="stSidebar"] code {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    border-radius: 10px !important;
    font-size: 0.75rem !important;
    line-height: 1.7 !important;
}
section[data-testid="stSidebar"] hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(0,212,255,0.1), transparent) !important;
}

/* BUTTONS */
.stButton > button {
    background: rgba(0,212,255,0.06) !important;
    border: 1px solid rgba(0,212,255,0.18) !important;
    border-radius: 10px !important;
    color: #00D4FF !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: rgba(0,212,255,0.14) !important;
    border-color: rgba(0,212,255,0.35) !important;
    box-shadow: 0 0 20px rgba(0,212,255,0.15) !important;
}

/* TOGGLE */
.stToggle > div > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(0,212,255,0.15) !important;
    border-radius: 20px !important;
}
.stToggle > div > div > div[data-checked="true"] {
    background: linear-gradient(135deg, #00D4FF, #0099cc) !important;
    border-color: #00D4FF !important;
    box-shadow: 0 0 12px rgba(0,212,255,0.4) !important;
}

/* SUCCESS/ERROR */
.stSuccess {
    background: rgba(0,255,136,0.08) !important;
    border: 1px solid rgba(0,255,136,0.25) !important;
    border-radius: 10px !important;
}

/* SCROLLBAR */
::-webkit-scrollbar { width: 4px !important; }
::-webkit-scrollbar-track { background: transparent !important; }
::-webkit-scrollbar-thumb { background: rgba(0,212,255,0.15) !important; border-radius: 2px !important; }

/* IFRAME container */
.stComponentsIframe {
    border: none !important;
    height: 100vh !important;
}
</style>
""", unsafe_allow_html=True)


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
    if "pending_response" not in st.session_state:
        st.session_state.pending_response = None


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
        st.markdown(f"<span style='color:rgba(255,255,255,0.3);font-size:0.75rem;'>v{APP_VERSION}</span>", unsafe_allow_html=True)
        st.markdown("---")

        st.markdown("### Commands")
        st.code(
            "play [song name]\nopen [website]\nsearch [query]\nwhat time is it\nwhat's the date\nsystem info\nremember [fact]\nwhat do I like",
            language=None,
        )

        st.markdown("---")
        st.markdown("### Sites")
        st.markdown("YouTube, Google, GitHub, Spotify, Netflix, Reddit, Twitter/X, Instagram, Stack Overflow, Wikipedia, Discord, Notion, ChatGPT")

        st.markdown("---")
        st.markdown("### AI")
        st.markdown("Add your free Groq API key to `.env`.")
        st.markdown("[Get key](https://console.groq.com)")

        st.markdown("---")
        st.markdown("### Voice")
        voice_enabled = st.toggle("Enable Voice", value=st.session_state.get("voice_enabled", False))
        st.session_state["voice_enabled"] = voice_enabled

        st.markdown("---")
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        if st.button("Clear Memory", use_container_width=True):
            st.session_state.memory.clear_memory()
            st.success("Done!")
            st.rerun()


def main():
    init_session_state()
    render_sidebar()

    user_input = chat_component(
        messages=st.session_state.messages,
        voice_enabled=st.session_state.get("voice_enabled", False),
        key="chat",
    )

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        response = process_command(user_input)
        st.session_state.messages.append({"role": "assistant", "content": response})

        if st.session_state.get("voice_enabled", False):
            speak_response(response)

        st.rerun()


if __name__ == "__main__":
    main()
