class CommandListHandler:
    COMMANDS = {
        "play [song]": "Play a song or video on YouTube",
        "open [site]": "Open a website (e.g., open github)",
        "search [query]": "Search Google for something",
        "what time is it": "Get the current time",
        "what's the date": "Get today's date",
        "system info": "Show hardware and OS information",
        "battery info": "Show battery status (laptops)",
        "network info": "Show network usage statistics",
        "remember [fact]": "Save something to memory",
        "what do I like": "Recall what you've told me",
        "what do you know about me": "See all stored memories",
    }

    def get_commands(self) -> str:
        response = "Here's what I can do:\n\n"
        for cmd, desc in self.COMMANDS.items():
            response += f"- **{cmd}**: {desc}\n"
        response += "\nOr just ask me anything — I'm happy to chat!"
        return response
