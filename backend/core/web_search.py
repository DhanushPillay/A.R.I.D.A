import requests
from duckduckgo_search import DDGS
from bs4 import BeautifulSoup


class WebSearchHandler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    def search(self, query: str, num_results: int = 5) -> list[dict]:
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=num_results))
                return [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("href", r.get("link", "")),
                        "snippet": r.get("body", r.get("snippet", "")),
                    }
                    for r in results
                ]
        except Exception as e:
            return [{"title": "Search error", "url": "", "snippet": str(e)}]

    def fetch_content(self, url: str, max_chars: int = 3000) -> str:
        try:
            resp = self.session.get(url, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            text = soup.get_text(separator="\n", strip=True)
            return text[:max_chars]
        except Exception:
            return ""

    def search_and_summarize(self, query: str, num_results: int = 3) -> str:
        results = self.search(query, num_results)
        if not results:
            return f'No results found for "{query}".'

        context_parts = []
        for i, r in enumerate(results, 1):
            part = f"[{i}] {r['title']}\n{r['snippet']}"
            if r["url"]:
                content = self.fetch_content(r["url"], max_chars=2000)
                if content:
                    part += f"\n{content}"
            context_parts.append(part)

        return "\n\n".join(context_parts)

    def deep_research(self, query: str, num_results: int = 5) -> str:
        results = self.search(query, num_results)
        if not results:
            return f'No results found for "{query}".'

        context_parts = []
        for i, r in enumerate(results, 1):
            part = f"[{i}] {r['title']}\nURL: {r['url']}\nSnippet: {r['snippet']}"
            if r["url"]:
                content = self.fetch_content(r["url"], max_chars=4000)
                if content:
                    part += f"\nFull content:\n{content}"
            context_parts.append(part)

        return "\n\n---\n\n".join(context_parts)
