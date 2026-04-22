from __future__ import annotations

import datetime as dt
from typing import Literal

import requests

from newsgenie.config import Settings


Category = Literal["technology", "finance", "sports"]


def _category_query(category: Category) -> str:
    if category == "technology":
        return "technology OR AI OR software OR cybersecurity"
    if category == "finance":
        return "markets OR stocks OR economy OR inflation OR earnings"
    if category == "sports":
        return "sports OR match OR league OR tournament"
    return category


def fetch_latest_news(settings: Settings, category: Category) -> list[dict]:
    """Fetch recent articles using NewsAPI.org.

    Returns a list of normalized article dicts: {title, source, published_at, url}.
    Raises RuntimeError on missing key or non-200 responses.
    """

    if not settings.news_api_key:
        raise RuntimeError("Missing NEWS_API_KEY")

    # Use /everything to allow keyword queries.
    endpoint = f"{settings.news_api_base_url.rstrip('/')}/everything"

    now = dt.datetime.utcnow()
    from_date = (now - dt.timedelta(days=2)).date().isoformat()

    params = {
        "q": _category_query(category),
        "from": from_date,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": settings.max_articles,
    }

    headers = {"X-Api-Key": settings.news_api_key}

    resp = requests.get(endpoint, params=params, headers=headers, timeout=settings.request_timeout_secs)
    if resp.status_code != 200:
        raise RuntimeError(f"News API error {resp.status_code}: {resp.text[:300]}")

    payload = resp.json()
    articles = payload.get("articles") or []

    normalized: list[dict] = []
    for a in articles:
        title = (a.get("title") or "").strip()
        url = (a.get("url") or "").strip()
        source = ((a.get("source") or {}).get("name") or "").strip() or "Unknown"
        published_at = (a.get("publishedAt") or "").strip()

        if not title or not url:
            continue

        normalized.append(
            {
                "title": title,
                "source": source,
                "published_at": published_at,
                "url": url,
            }
        )

    return normalized
