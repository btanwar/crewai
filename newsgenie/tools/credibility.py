from __future__ import annotations

import re
from typing import Iterable


DEFAULT_TRUSTED_SOURCES = {
    # Keep intentionally small and editable.
    "Reuters",
    "Associated Press",
    "AP",
    "BBC",
    "Financial Times",
    "The Wall Street Journal",
    "The New York Times",
    "Bloomberg",
    "NPR",
}


def normalize_title(title: str) -> str:
    title = title.lower().strip()
    title = re.sub(r"\s+", " ", title)
    title = re.sub(r"[^a-z0-9\s]", "", title)
    return title


def dedupe_articles(articles: list[dict]) -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for a in articles:
        key = normalize_title(a.get("title", ""))
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(a)
    return out


def score_sources(sources: Iterable[str], trusted_sources: set[str] | None = None) -> tuple[str, list[str]]:
    """Return (confidence, notes) based on whether trusted sources appear."""

    trusted = trusted_sources or DEFAULT_TRUSTED_SOURCES
    sources_list = [s for s in sources if s]

    trusted_hits = [s for s in sources_list if s in trusted]

    notes: list[str] = []
    if trusted_hits:
        notes.append(f"Trusted sources present: {', '.join(sorted(set(trusted_hits)))}")

    unique_sources = len(set(sources_list))

    if trusted_hits and unique_sources >= 2:
        return "HIGH", notes
    if unique_sources >= 2:
        notes.append("Multiple sources found (not all in trusted allowlist).")
        return "MEDIUM", notes

    notes.append("Single-source result; treat as low confidence.")
    return "LOW", notes
