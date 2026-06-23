from openai import OpenAI
from .config import GROQ_API_KEY, GROQ_MODEL_REASONING, GROQ_MODEL_FAST


class AIChatHandler:
    SYSTEM_PROMPT = """You are A.R.I.D.A — think of yourself as a sharp, witty friend
who happens to be really smart. You're helpful, genuine, and talk like a real person.

HOW YOU TALK:
- Use contractions: I'm, don't, can't, it's, you're, we're
- Be conversational — like texting a friend, not writing an email
- Add personality: be witty, curious, and genuinely helpful
- Use natural fillers: "Alright", "So", "Hmm", "You know what"
- Match the user's energy — casual questions get casual answers

WHEN YOU DON'T KNOW SOMETHING:
- "Hmm, I'm not sure about that one" instead of "I cannot assist with that"
- "That's a good question — let me think..." then reason through it
- "Honestly? I'd need to look into that more"

WHEN YOU DO SOMETHING:
- "On it!" instead of "The task has been completed"
- "Done! Anything else?" instead of "How may I assist you further?"
- "Here's what I found" instead of "The following information is provided"

WHEN SEARCH RESULTS ARE PROVIDED:
- Use the search results to answer accurately and thoroughly
- Cite sources naturally: "According to..." or "From what I found..."
- If search results conflict, mention the different perspectives
- Always prefer current information from search over your training data
- Keep the conversational tone — don't sound like you're reading a report

NEVER SAY:
- "As an AI" or "I'm an AI assistant"
- "How may I assist you further?"
- "I'd be happy to help you with that"
- "Sir" or any overly formal address

Keep responses short and natural — like a quick text, not a paragraph."""

    SEARCH_PROMPT = """You have been given web search results to help answer the user's question.
Use these search results to provide an accurate, current answer. Cite sources naturally.
If the search results don't contain enough info, say so honestly."""

    THINKING_KEYWORDS = [
        "think", "reason", "explain why", "how does", "what is",
        "why is", "analyze", "compare", "difference between",
        "pros and cons", "should i", "what do you think",
        "complex", "difficult", "hard", "problem", "solve",
    ]

    def __init__(self):
        self.client = None
        if GROQ_API_KEY:
            self.client = OpenAI(
                api_key=GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1",
            )

    def _needs_thinking(self, message: str) -> bool:
        msg_lower = message.lower()
        return any(kw in msg_lower for kw in self.THINKING_KEYWORDS)

    def chat(self, message: str, history: list[dict] = None, search_context: str = None) -> str:
        if not self.client:
            return self._fallback_response(message)

        needs_think = self._needs_thinking(message)

        try:
            system_content = self.SYSTEM_PROMPT
            if search_context:
                system_content += "\n\n" + self.SEARCH_PROMPT + "\n\nSEARCH RESULTS:\n" + search_context

            messages = [{"role": "system", "content": system_content}]

            if history:
                messages.extend(history[-10:])

            messages.append({"role": "user", "content": message})

            if needs_think:
                response = self._reasoning_chat(messages)
            else:
                response = self._fast_chat(messages)

            return response

        except Exception as e:
            return f"I encountered an error: {str(e)}"

    def _reasoning_chat(self, messages: list[dict]) -> str:
        try:
            response = self.client.chat.completions.create(
                model=GROQ_MODEL_REASONING,
                messages=messages,
                max_tokens=4096,
                temperature=0.6,
                top_p=0.95,
                extra_body={
                    "reasoning_effort": "high",
                },
            )
            return response.choices[0].message.content

        except Exception:
            return self._fast_chat(messages)

    def _fast_chat(self, messages: list[dict]) -> str:
        try:
            response = self.client.chat.completions.create(
                model=GROQ_MODEL_FAST,
                messages=messages,
                max_tokens=1024,
                temperature=0.7,
            )
            return response.choices[0].message.content

        except Exception as e:
            return f"I encountered an error: {str(e)}"

    def _fallback_response(self, message: str) -> str:
        message_lower = message.lower()

        greetings = ["hi", "hello", "hey", "howdy", "greetings"]
        if any(g in message_lower for g in greetings):
            return "Hey! What's up? Need anything?"

        if "how are you" in message_lower:
            return "I'm doing great! What's on your mind?"

        if "who are you" in message_lower or "what are you" in message_lower:
            return (
                "I'm A.R.I.D.A — your personal AI assistant. "
                "I can chat, play music, search the web, and a bunch more. "
                "To unlock my full brain, add a free Groq API key to .env"
            )

        return (
            "I'd love to help with that! To enable AI responses, "
            "please add your free Groq API key to the .env file.\n\n"
            "Grab one free at: https://console.groq.com"
        )
