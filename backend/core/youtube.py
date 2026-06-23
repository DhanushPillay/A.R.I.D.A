import webbrowser
from youtube_search import YoutubeSearch


class YouTubeHandler:
    def search_and_play(self, query: str) -> tuple[str, str]:
        try:
            results = YoutubeSearch(query, max_results=3).to_dict()

            if not results:
                return f"No results found for '{query}'.", ""

            first_video = results[0]
            title = first_video.get("title", "Unknown")
            video_id = first_video.get("id", "")
            url = f"https://www.youtube.com/watch?v={video_id}"

            return f'Playing "{title}" for you!', url

        except Exception as e:
            return f"Error searching YouTube: {str(e)}", ""

    def search_only(self, query: str) -> tuple[str, str]:
        try:
            results = YoutubeSearch(query, max_results=5).to_dict()

            if not results:
                return f"No results found for '{query}'.", ""

            response = f"Top results for '{query}':\n\n"
            for i, video in enumerate(results, 1):
                title = video.get("title", "Unknown")
                channel = video.get("channel", "Unknown")
                duration = video.get("duration", "N/A")
                response += f"{i}. **{title}**\n   {channel} | {duration}\n\n"

            return response, ""

        except Exception as e:
            return f"Error searching YouTube: {str(e)}", ""
