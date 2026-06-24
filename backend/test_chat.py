import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from core import CommandParser, AIChatHandler, MemoryHandler, WebSearchHandler
from core.command_parser import Intent

parser = CommandParser()
memory = MemoryHandler()
web_search = WebSearchHandler()
ai_chat = AIChatHandler()

msg = "hi"
intent, query = parser.parse(msg)
print(f"Intent: {intent}")

msg_lower = msg.lower().strip()
greetings = {"hi", "hello", "hey", "how are you", "how's it going", "what's up", "sup", "yo"}
should_search = (
    len(msg_lower) > 15
    and msg_lower not in greetings
    and not any(msg_lower.startswith(g + " ") or msg_lower == g for g in greetings)
)
print(f"Should search: {should_search}")

history = memory.get_conversation_history("test-conv")
print(f"History count: {len(history)}")

try:
    response = ai_chat.chat(msg, history, "")
    print(f"Response: {response}")
except Exception as e:
    print(f"Error in ai_chat.chat: {e}")
    import traceback
    traceback.print_exc()
