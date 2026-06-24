import json
import os
import uuid
from datetime import datetime
from .config import MEMORY_FILE, MAX_MEMORY_ENTRIES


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

    # ─── Facts ─────────────────────────────────────────────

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
        return "Got it — I'll remember that!"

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

    # ─── Conversations (multi-session) ─────────────────────

    def _ensure_conversations_structure(self, data: dict):
        """Migrate old flat conversation list to new structured format if needed."""
        conversations = data.get("conversations", [])
        if conversations and isinstance(conversations[0], dict) and "user" in conversations[0]:
            # Old format: flat list of {user, assistant, timestamp}
            # Migrate to new format
            migrated = []
            if conversations:
                msgs = []
                for entry in conversations:
                    msgs.append({"role": "user", "content": entry["user"], "timestamp": entry.get("timestamp", "")})
                    msgs.append({"role": "assistant", "content": entry["assistant"], "timestamp": entry.get("timestamp", "")})
                first_msg = conversations[0].get("user", "New conversation")
                migrated.append({
                    "id": str(uuid.uuid4()),
                    "title": first_msg[:50],
                    "messages": msgs,
                    "createdAt": conversations[0].get("timestamp", datetime.now().isoformat()),
                })
            data["conversations"] = migrated

    def list_conversations(self) -> list[dict]:
        data = self._load_data()
        self._ensure_conversations_structure(data)
        conversations = data.get("conversations", [])
        result = []
        for conv in conversations:
            result.append({
                "id": conv["id"],
                "title": conv["title"],
                "createdAt": conv.get("createdAt", ""),
            })
        return sorted(result, key=lambda x: x["createdAt"], reverse=True)

    def get_conversation(self, conv_id: str) -> dict | None:
        data = self._load_data()
        self._ensure_conversations_structure(data)
        for conv in data.get("conversations", []):
            if conv["id"] == conv_id:
                return {
                    "id": conv["id"],
                    "title": conv["title"],
                    "messages": conv.get("messages", []),
                    "createdAt": conv.get("createdAt", ""),
                }
        return None

    def create_conversation(self, title: str = "New chat") -> dict:
        data = self._load_data()
        self._ensure_conversations_structure(data)
        conv_id = str(uuid.uuid4())
        conv = {
            "id": conv_id,
            "title": title[:50],
            "messages": [],
            "createdAt": datetime.now().isoformat(),
        }
        data["conversations"].append(conv)
        self._save_data(data)
        return {"id": conv_id, "title": conv["title"], "createdAt": conv["createdAt"]}

    def save_message_to_conversation(self, conv_id: str, role: str, content: str):
        data = self._load_data()
        self._ensure_conversations_structure(data)
        for conv in data["conversations"]:
            if conv["id"] == conv_id:
                msg = {
                    "role": role,
                    "content": content,
                    "timestamp": datetime.now().isoformat(),
                }
                conv["messages"].append(msg)
                # Auto-generate title from first user message
                if role == "user" and len(conv["messages"]) <= 2:
                    conv["title"] = content[:50]
                self._save_data(data)
                return
        # Conversation not found — create it
        self.create_conversation(content[:50])
        self.save_message_to_conversation(conv_id, role, content)

    def delete_conversation(self, conv_id: str) -> bool:
        data = self._load_data()
        self._ensure_conversations_structure(data)
        before = len(data.get("conversations", []))
        data["conversations"] = [
            c for c in data.get("conversations", []) if c["id"] != conv_id
        ]
        self._save_data(data)
        return len(data["conversations"]) < before

    def get_conversation_history(self, conv_id: str = None, limit: int = 10) -> list[dict]:
        """Get history for AI chat context. If conv_id provided, use that conversation."""
        if conv_id:
            conv = self.get_conversation(conv_id)
            if conv:
                history = []
                for msg in conv["messages"][-limit * 2:]:
                    history.append({"role": msg["role"], "content": msg["content"]})
                return history

        # Fallback: return last N messages from most recent conversation
        data = self._load_data()
        conversations = data.get("conversations", [])
        if not conversations:
            return []
        last_conv = conversations[-1]
        if isinstance(last_conv, dict) and "messages" in last_conv:
            history = []
            for msg in last_conv["messages"][-limit * 2:]:
                history.append({"role": msg["role"], "content": msg["content"]})
            return history
        return []

    def get_memory_stats(self) -> dict:
        """Get memory usage statistics."""
        data = self._load_data()
        facts_count = len(data.get("facts", []))
        conversations_count = len(data.get("conversations", []))
        total_messages = sum(
            len(conv.get("messages", []))
            for conv in data.get("conversations", [])
        )
        return {
            "facts": facts_count,
            "conversations": conversations_count,
            "total_messages": total_messages,
        }
