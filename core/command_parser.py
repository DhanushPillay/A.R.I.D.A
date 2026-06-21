import re
from enum import Enum


class Intent(Enum):
    YOUTUBE = "youtube"
    WEB_OPEN = "web_open"
    WEB_SEARCH = "web_search"
    TIME = "time"
    DATE = "date"
    SYSTEM_INFO = "system_info"
    MEMORY_SAVE = "memory_save"
    MEMORY_RECALL = "memory_recall"
    COMMANDS = "commands"
    AI_CHAT = "ai_chat"
    UNKNOWN = "unknown"


class CommandParser:
    PATTERNS = {
        Intent.YOUTUBE: [
            r"play\s+(.+?)(?:\s+on\s+youtube)?$",
            r"youtube\s+(.+)",
            r"watch\s+(.+?)(?:\s+on\s+youtube)?$",
        ],
        Intent.WEB_OPEN: [
            r"open\s+(.+?)(?:\s+website)?$",
            r"launch\s+(.+)",
            r"go\s+to\s+(.+)",
        ],
        Intent.WEB_SEARCH: [
            r"search\s+(?:for\s+)?(.+)",
            r"google\s+(.+)",
            r"look\s+up\s+(.+)",
        ],
        Intent.TIME: [
            r"what(?:'s|\s+is)\s+the\s+time",
            r"what\s+time\s+is\s+it",
            r"current\s+time",
            r"time\s+now",
        ],
        Intent.DATE: [
            r"what(?:'s|\s+is)\s+the\s+date",
            r"what\s+day\s+is\s+it",
            r"current\s+date",
            r"today(?:'s|\s+is)\s+date",
        ],
        Intent.SYSTEM_INFO: [
            r"system\s+info",
            r"computer\s+info",
            r"device\s+info",
            r"hardware\s+info",
        ],
        Intent.MEMORY_SAVE: [
            r"remember\s+(?:that\s+)?(.+)",
            r"save\s+(?:that\s+)?(.+)",
            r"note\s+(?:that\s+)?(.+)",
        ],
        Intent.MEMORY_RECALL: [
            r"what\s+do\s+I\s+(?:like|want|need|prefer)",
            r"what\s+did\s+I\s+(?:say|tell|ask)",
            r"recall\s+(.+)",
            r"what\s+do\s+you\s+know\s+about\s+me",
        ],
        Intent.COMMANDS: [
            r"what\s+can\s+you\s+do",
            r"commands",
            r"help",
            r"options",
        ],
    }

    GREETING_PATTERN = r"^(hi|hello|hey|howdy|greetings|sup|yo)\b"

    def parse(self, text: str) -> tuple[Intent, str]:
        text = text.strip().lower()

        if re.match(self.GREETING_PATTERN, text):
            return Intent.AI_CHAT, text

        for intent, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    captured = match.group(1) if match.lastindex else ""
                    return intent, captured.strip()

        return Intent.AI_CHAT, text

    def extract_search_term(self, text: str) -> str:
        remove_words = [
            "play", "search", "for", "on", "youtube", "google",
            "look", "up", "open", "watch", "launch", "go", "to",
        ]
        words = text.split()
        filtered = [w for w in words if w.lower() not in remove_words]
        return " ".join(filtered) if filtered else text
