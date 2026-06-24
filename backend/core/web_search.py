from ddgs import DDGS


class WebSearchHandler:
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
        except Exception:
            return []

    def search_and_summarize(self, query: str, num_results: int = 3) -> tuple[str, bool]:
        results = self.search(query, num_results)
        if not results:
            return "", False

        context_parts = []
        for i, r in enumerate(results, 1):
            part = f"[{i}] {r['title']}\n{r['snippet']}"
            if r["url"]:
                part += f"\nURL: {r['url']}"
            context_parts.append(part)

        return "\n\n".join(context_parts), True

    def deep_research(self, query: str, num_results: int = 5) -> str:
        results = self.search(query, num_results)
        if not results:
            return f'No results found for "{query}".'

        context_parts = []
        for i, r in enumerate(results, 1):
            part = f"[{i}] {r['title']}\nURL: {r['url']}\nSnippet: {r['snippet']}"
            context_parts.append(part)

        return "\n\n---\n\n".join(context_parts)
