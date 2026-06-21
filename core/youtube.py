import webbrowser
from youtube_search import YoutubeSearch


class YouTubeHandler:
    def search_and_play(self, query: str) -> str:
        try:
            results = YoutubeSearch(query, max_results=3).to_dict()

            if not results:
                return f"No results found for '{query}'."

            first_video = results[0]
            title = first_video.get("title", "Unknown")
            video_id = first_video.get("id", "")
            url = f"https://www.youtube.com/watch?v={video_id}"

            webbrowser.open(url)

            return f'Playing "{title}" on YouTube!'

        except Exception as e:
            return f"Error searching YouTube: {str(e)}"

    def search_only(self, query: str) -> str:
        try:
            results = YoutubeSearch(query, max_results=5).to_dict()

            if not results:
                return f"No results found for '{query}'."

            response = f"Top results for '{query}':\n\n"
            for i, video in enumerate(results, 1):
                title = video.get("title", "Unknown")
                channel = video.get("channel", "Unknown")
                duration = video.get("duration", "N/A")
                response += f"{i}. {title}\n   Channel: {channel} | Duration: {duration}\n\n"

            return response

        except Exception as e:
            return f"Error searching YouTube: {str(e)}"
