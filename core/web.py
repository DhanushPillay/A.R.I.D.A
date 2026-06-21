import webbrowser


WEBSITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "github": "https://www.github.com",
    "spotify": "https://www.spotify.com",
    "netflix": "https://www.netflix.com",
    "reddit": "https://www.reddit.com",
    "twitter": "https://www.twitter.com",
    "x": "https://www.x.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "linkedin": "https://www.linkedin.com",
    "stackoverflow": "https://stackoverflow.com",
    "stack overflow": "https://stackoverflow.com",
    "wikipedia": "https://www.wikipedia.org",
    "amazon": "https://www.amazon.com",
    "discord": "https://www.discord.com",
    "notion": "https://www.notion.so",
    "chatgpt": "https://chat.openai.com",
    "openai": "https://www.openai.com",
    "claude": "https://claude.ai",
    "gemini": "https://gemini.google.com",
}


class WebHandler:
    def open_website(self, name: str) -> str:
        name_lower = name.lower().strip()

        if name_lower in WEBSITES:
            url = WEBSITES[name_lower]
            webbrowser.open(url)
            return f"Opening {name}!"

        if not name_lower.startswith("http"):
            url = f"https://www.{name_lower}.com"
        else:
            url = name_lower

        try:
            webbrowser.open(url)
            return f"Opening {name}!"
        except Exception as e:
            return f"Error opening {name}: {str(e)}"

    def google_search(self, query: str) -> str:
        url = f"https://www.google.com/search?q={query}"
        try:
            webbrowser.open(url)
            return f'Searching Google for "{query}"!'
        except Exception as e:
            return f"Error searching: {str(e)}"
