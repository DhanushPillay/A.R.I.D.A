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
    "perplexity": "https://www.perplexity.ai",
    "midjourney": "https://www.midjourney.com",
    "pinterest": "https://www.pinterest.com",
    "tiktok": "https://www.tiktok.com",
    "twitch": "https://www.twitch.tv",
    "steam": "https://store.steampowered.com",
    "medium": "https://medium.com",
    "devto": "https://dev.to",
    "hackernews": "https://news.ycombinator.com",
    "producthunt": "https://www.producthunt.com",
    "figma": "https://www.figma.com",
    "canva": "https://www.canva.com",
    "notion": "https://www.notion.so",
    "trello": "https://trello.com",
    "slack": "https://slack.com",
    "zoom": "https://zoom.us",
    "teams": "https://teams.microsoft.com",
}


class WebHandler:
    def open_website(self, name: str) -> str:
        name_lower = name.lower().strip()

        if name_lower in WEBSITES:
            url = WEBSITES[name_lower]
            webbrowser.open(url)
            return f"Opening {name} for you!"

        if not name_lower.startswith("http"):
            url = f"https://www.{name_lower}.com"
        else:
            url = name_lower

        try:
            webbrowser.open(url)
            return f"Opening {name} for you!"
        except Exception as e:
            return f"Error opening {name}: {str(e)}"

    def google_search(self, query: str) -> str:
        url = f"https://www.google.com/search?q={query}"
        try:
            webbrowser.open(url)
            return f'Here you go — searching for "{query}"!'
        except Exception as e:
            return f"Error searching: {str(e)}"
