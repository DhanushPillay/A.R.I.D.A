import json
from openai import OpenAI
from .config import GROQ_API_KEY, GROQ_MODELS, TASK_KEYWORDS
from .tools import TOOLS, execute_tool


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

LOCAL COMPUTER CONTROL:
You have access to tools for controlling the user's computer.
- When asked to open an app, use the open_application tool
- When asked to open a folder/drive, use the open_file_explorer tool
- When asked to run a command, use the run_command tool
- When asked to open a website, use the open_website tool
- When asked to search for files, use the search_files tool
- Always confirm what you did after executing a tool

NEVER SAY:
- "As an AI" or "I'm an AI assistant"
- "How may I assist you further?"
- "I'd be happy to help you with that"
- "Sir" or any overly formal address

Keep responses short and natural — like a quick text, not a paragraph."""

    CODING_PROMPT = """You are A.R.I.D.A, an expert coding assistant. You write clean, efficient code.

RULES:
- Always use proper code blocks with language tags (```python, ```javascript, etc.)
- Explain your approach briefly before the code
- If debugging, explain the root cause first, then the fix
- Use modern best practices and conventions
- If the user doesn't specify a language, infer from context or ask
- Keep explanations concise — let the code speak for itself"""

    SEARCH_PROMPT = """You have been given web search results to help answer the user's question.
Use these search results to provide an accurate, current answer. Cite sources naturally.
If the search results don't contain enough info, say so honestly."""

    THINKING_KEYWORDS = [
        "think", "reason", "explain why", "how does", "what is",
        "why is", "analyze", "compare", "difference between",
        "pros and cons", "should i", "what do you think",
        "complex", "difficult", "hard", "problem", "solve",
    ]

    UNCERTAINTY_SIGNALS = [
        "i'm not sure", "i don't know", "i'm not familiar",
        "i don't have information", "i'm unable to",
        "i cannot find", "i can't find", "i don't have that info",
        "not certain", "i can't answer", "i'm not certain",
        "i don't recall", "not aware of", "no information",
    ]

    def __init__(self):
        self.client = None
        if GROQ_API_KEY:
            self.client = OpenAI(
                api_key=GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1",
            )

    def _detect_task(self, message: str) -> str:
        msg_lower = message.lower()
        for task, keywords in TASK_KEYWORDS.items():
            if any(kw in msg_lower for kw in keywords):
                return task
        if any(kw in msg_lower for kw in self.THINKING_KEYWORDS):
            return "reasoning"
        return "chat"

    def _resolve_model(self, task: str, model_mode: str | None) -> str:
        if model_mode and model_mode != "auto":
            return GROQ_MODELS.get(model_mode, GROQ_MODELS["fast"])
        task_model = GROQ_MODELS.get(task)
        if task_model:
            return task_model
        return GROQ_MODELS["fast"]

    def _signals_uncertainty(self, response: str) -> bool:
        response_lower = response.lower()
        return any(signal in response_lower for signal in self.UNCERTAINTY_SIGNALS)

    def chat(self, message: str, history: list[dict] = None, search_context: str = None, model_mode: str | None = None, enable_tools: bool = True) -> tuple[str, str, list[dict]]:
        """Chat with tool-calling support.

        Returns:
            tuple of (response_text, model_name, tool_actions)
        """
        if not self.client:
            return self._fallback_response(message), "none", []

        task = self._detect_task(message)
        model = self._resolve_model(task, model_mode)

        try:
            system_content = self.SYSTEM_PROMPT
            if task == "coding":
                system_content = self.CODING_PROMPT
            if search_context:
                system_content += "\n\n" + self.SEARCH_PROMPT + "\n\nSEARCH RESULTS:\n" + search_context

            messages = [{"role": "system", "content": system_content}]

            if history:
                messages.extend(history[-10:])

            messages.append({"role": "user", "content": message})

            # Tool-calling loop
            tool_actions = []
            tools = TOOLS if enable_tools else None

            for _ in range(5):  # Max 5 tool iterations
                response = self._call_model_with_tools(messages, model, tools)

                # Check if model wants to call tools
                if response.tool_calls:
                    # Add assistant message with tool calls
                    messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": response.tool_calls,
                    })

                    # Execute each tool call
                    for tc in response.tool_calls:
                        func_name = tc.function.name
                        try:
                            func_args = json.loads(tc.function.arguments)
                        except json.JSONDecodeError:
                            func_args = {}

                        result = execute_tool(func_name, func_args)
                        tool_actions.append({
                            "tool": func_name,
                            "arguments": func_args,
                            "result": result,
                        })

                        # Add tool result to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": result,
                        })

                    # Continue loop — model will generate final response
                    continue

                # No tool calls — return final text response
                return response.content or "", model, tool_actions

            # If we hit the loop limit, get final response without tools
            final_response = self._call_model(messages, model)
            return final_response, model, tool_actions

        except Exception as e:
            return f"I encountered an error: {str(e)}", model, []

    def _call_model_with_tools(self, messages: list[dict], model: str, tools: list[dict] = None):
        """Call model with optional tool support. Returns response object."""
        is_reasoning = model in ("openai/gpt-oss-120b", "qwen-qwq-32b")
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "max_tokens": 4096 if is_reasoning else 1024,
                "temperature": 0.6 if is_reasoning else 0.7,
            }
            if is_reasoning:
                kwargs["top_p"] = 0.95
                kwargs["extra_body"] = {"reasoning_effort": "high"}

            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message

        except Exception:
            # Fallback to fast model without tools
            fallback = GROQ_MODELS["fast"]
            if model != fallback:
                return self._call_model_with_tools(messages, fallback, tools)
            # Last resort — return a simple text response
            class SimpleMessage:
                def __init__(self):
                    self.content = "I encountered an error connecting to the AI service."
                    self.tool_calls = None
            return SimpleMessage()

    def _call_model(self, messages: list[dict], model: str) -> str:
        """Call model without tools. Returns text response."""
        is_reasoning = model in ("openai/gpt-oss-120b", "qwen-qwq-32b")
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "max_tokens": 4096 if is_reasoning else 1024,
                "temperature": 0.6 if is_reasoning else 0.7,
            }
            if is_reasoning:
                kwargs["top_p"] = 0.95
                kwargs["extra_body"] = {"reasoning_effort": "high"}

            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content

        except Exception:
            fallback = GROQ_MODELS["fast"]
            if model != fallback:
                return self._call_model(messages, fallback)
            return f"I encountered an error connecting to the AI service."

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
