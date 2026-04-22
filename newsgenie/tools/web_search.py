from __future__ import annotations

from duckduckgo_search import DDGS


def web_search(query: str, max_results: int = 6) -> list[dict]:
    """Web search fallback using DuckDuckGo.

    Returns a list of {title, url, snippet, source}.
    """

    results: list[dict] = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            title = (r.get("title") or "").strip()
            url = (r.get("href") or "").strip() or (r.get("url") or "").strip()
            snippet = (r.get("body") or "").strip()
            if not title or not url:
                continue
            results.append(
                {
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                    "source": "web",
                }
            )

    return results
