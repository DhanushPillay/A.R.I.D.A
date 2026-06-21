import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "A.R.I.D.A"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Advanced Reasoning & Intelligent Digital Assistant"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

GROQ_MODEL_REASONING = "openai/gpt-oss-120b"
GROQ_MODEL_FAST = "llama-3.3-70b-versatile"
GROQ_MODEL_DEFAULT = GROQ_MODEL_REASONING

MEMORY_FILE = "memory/chat_history.json"
MAX_MEMORY_ENTRIES = 100
