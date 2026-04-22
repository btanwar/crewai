from __future__ import annotations

import os
from dataclasses import dataclass


def _get_int(name: str, default: int) -> int:
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_float(name: str, default: float) -> float:
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_base_url: str | None
    openai_chat_completions_url: str | None

    # Azure OpenAI (optional)
    azure_openai_endpoint: str | None
    azure_openai_api_version: str | None
    azure_openai_deployment: str | None

    model: str

    news_api_key: str | None
    news_api_base_url: str

    max_articles: int
    request_timeout_secs: float


def load_settings() -> Settings:
    azure_deployment = (
        os.environ.get("AZURE_OPENAI_DEPLOYMENT")
        or os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME")
        or None
    )

    return Settings(
        openai_api_key=os.environ.get("OPENAI_API_KEY") or None,
        openai_base_url=os.environ.get("OPENAI_BASE_URL") or None,
        openai_chat_completions_url=os.environ.get("OPENAI_CHAT_COMPLETIONS_URL") or None,
        azure_openai_endpoint=os.environ.get("AZURE_OPENAI_ENDPOINT") or None,
        azure_openai_api_version=os.environ.get("AZURE_OPENAI_API_VERSION") or None,
        azure_openai_deployment=azure_deployment,
        model=os.environ.get("NEWSGENIE_MODEL", "gpt-4o-mini"),
        news_api_key=os.environ.get("NEWS_API_KEY") or None,
        news_api_base_url=os.environ.get("NEWS_API_BASE_URL", "https://newsapi.org/v2"),
        max_articles=_get_int("NEWSGENIE_MAX_ARTICLES", 6),
        request_timeout_secs=_get_float("NEWSGENIE_REQUEST_TIMEOUT_SECS", 20.0),
    )
