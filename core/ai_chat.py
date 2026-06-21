from openai import OpenAI
from config import GROQ_API_KEY, GROQ_MODEL_REASONING, GROQ_MODEL_FAST


class AIChatHandler:
    SYSTEM_PROMPT = """You are A.R.I.D.A (Advanced Reasoning & Intelligent Digital Assistant),
an AI assistant created to help users with various tasks. You are helpful, concise,
and have a slightly formal but friendly tone. You can assist with general questions,
provide information, and help with various tasks. Keep responses concise unless
the user asks for detail."""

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

    def chat(self, message: str, history: list[dict] = None) -> str:
        if not self.client:
            return self._fallback_response(message)

        needs_think = self._needs_thinking(message)

        try:
            messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]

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
            return "Hello, sir! How may I assist you today?"

        if "how are you" in message_lower:
            return "I'm running at optimal efficiency, sir. How can I help?"

        if "who are you" in message_lower or "what are you" in message_lower:
            return (
                "I am A.R.I.D.A - Advanced Reasoning & Intelligent Digital Assistant. "
                "I'm designed to help you with various tasks. To enable AI chat features, "
                "please set your GROQ_API_KEY in the .env file."
            )

        return (
            "I'd love to help with that! To enable AI responses, "
            "please add your free Groq API key to the .env file.\n\n"
            "Get your free key at: https://console.groq.com"
        )
