import json
import os
from datetime import datetime
from config import MEMORY_FILE, MAX_MEMORY_ENTRIES


class MemoryHandler:
    def __init__(self):
        self.memory_file = MEMORY_FILE
        self._ensure_file()

    def _ensure_file(self):
        os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
        if not os.path.exists(self.memory_file):
            self._save_data({"facts": [], "conversations": []})

    def _load_data(self) -> dict:
        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"facts": [], "conversations": []}

    def _save_data(self, data: dict):
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def save_fact(self, fact: str) -> str:
        data = self._load_data()

        entry = {
            "fact": fact,
            "timestamp": datetime.now().isoformat(),
        }

        data["facts"].append(entry)

        if len(data["facts"]) > MAX_MEMORY_ENTRIES:
            data["facts"] = data["facts"][-MAX_MEMORY_ENTRIES:]

        self._save_data(data)
        return f"Got it — I'll remember that!"

    def recall_facts(self) -> str:
        data = self._load_data()
        facts = data.get("facts", [])

        if not facts:
            return "I don't have anything stored yet — tell me something to remember!"

        response = "Here's what I remember about you:\n\n"
        for i, entry in enumerate(facts[-10:], 1):
            timestamp = entry.get("timestamp", "Unknown time")
            try:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%b %d, %Y")
            except ValueError:
                time_str = "Unknown date"
            response += f"{i}. {entry['fact']} (saved {time_str})\n"

        return response

    def save_conversation(self, user_msg: str, assistant_msg: str):
        data = self._load_data()

        entry = {
            "user": user_msg,
            "assistant": assistant_msg,
            "timestamp": datetime.now().isoformat(),
        }

        data["conversations"].append(entry)

        if len(data["conversations"]) > MAX_MEMORY_ENTRIES:
            data["conversations"] = data["conversations"][-MAX_MEMORY_ENTRIES:]

        self._save_data(data)

    def get_conversation_history(self, limit: int = 10) -> list[dict]:
        data = self._load_data()
        conversations = data.get("conversations", [])

        history = []
        for entry in conversations[-limit:]:
            history.append({"role": "user", "content": entry["user"]})
            history.append({"role": "assistant", "content": entry["assistant"]})

        return history

    def search_memory(self, query: str) -> str:
        data = self._load_data()
        facts = data.get("facts", [])

        query_lower = query.lower()
        matches = [
            f for f in facts
            if query_lower in f.get("fact", "").lower()
        ]

        if not matches:
            return f"Hmm, I don't have anything about '{query}' stored."

        response = f"Memories related to '{query}':\n\n"
        for entry in matches[-5:]:
            response += f"- {entry['fact']}\n"

        return response

    def clear_memory(self) -> str:
        self._save_data({"facts": [], "conversations": []})
        return "Memory wiped clean!"
