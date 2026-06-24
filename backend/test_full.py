import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from core import CommandParser, YouTubeHandler, WebHandler, SystemHandler, AIChatHandler, MemoryHandler, CommandListHandler, WebSearchHandler
from core.command_parser import Intent

parser = CommandParser()
youtube = YouTubeHandler()
web = WebHandler()
system = SystemHandler()
ai_chat = AIChatHandler()
memory = MemoryHandler()
commands = CommandListHandler()
web_search = WebSearchHandler()

# Simulate the full endpoint
req_message = "hi"
req_conv_id = None

intent, query = parser.parse(req_message)
actions = []
conv_id = req_conv_id or ""
search_context = None
searched = False

print(f"Intent: {intent}, query: {query}")

if not conv_id:
    conv = memory.create_conversation(req_message[:50])
    conv_id = conv["id"]
    print(f"Created conversation: {conv_id}")

msg_lower = req_message.lower().strip()
greetings = {"hi", "hello", "hey", "how are you", "how's it going", "what's up", "sup", "yo"}
should_search = (
    len(msg_lower) > 15
    and msg_lower not in greetings
    and not any(msg_lower.startswith(g + " ") or msg_lower == g for g in greetings)
)
print(f"Should search: {should_search}")

if should_search:
    try:
        searched, search_context = web_search.search_and_summarize(req_message)
    except Exception:
        searched, search_context = False, ""
else:
    searched, search_context = False, ""

print(f"Searched: {searched}")

history = memory.get_conversation_history(conv_id)
print(f"History: {len(history)} items")

response = ai_chat.chat(req_message, history, search_context)
print(f"Response: {response}")

memory.save_message_to_conversation(conv_id, "user", req_message)
memory.save_message_to_conversation(conv_id, "assistant", response)

print("SUCCESS - full flow works")
