import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "A.R.I.D.A"
APP_VERSION = "1.0.0"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

GROQ_MODELS = {
    "auto": None,
    "fast": "llama-3.3-70b-versatile",
    "reasoning": "openai/gpt-oss-120b",
    "coding": "openai/gpt-oss-120b",
    "writing": "openai/gpt-oss-120b",
}

TASK_KEYWORDS = {
    "coding": [
        "code", "function", "class", "debug", "error", "python", "javascript",
        "html", "css", "api", "git", "fix bug", "implement", "refactor",
        "program", "script", "compile", "syntax", "variable", "loop",
        "algorithm", "database", "sql", "regex", "terminal", "command line",
        "npm", "pip", "docker", "react", "typescript", "rust", "java", "c++",
    ],
    "writing": [
        "write", "essay", "article", "story", "draft", "rewrite", "paraphrase",
        "blog", "content", "letter", "email", "summary", "summarize", "poem",
        "creative", "narrative", "description", "copywriting", "speech",
    ],
}

MEMORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "memory", "chat_history.json")
MAX_MEMORY_ENTRIES = 100
