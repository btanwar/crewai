from __future__ import annotations

from typing import Any, Literal, NotRequired, TypedDict


Category = Literal["technology", "finance", "sports"]
Intent = Literal["NEWS_REQUEST", "GENERAL_QA", "HYBRID", "CLARIFY"]
Confidence = Literal["HIGH", "MEDIUM", "LOW"]


class Article(TypedDict):
    title: str
    source: str
    published_at: str
    url: str
    summary: NotRequired[str]


class NewsBundle(TypedDict):
    category: Category
    articles: list[Article]
    credibility_notes: list[str]
    confidence: Confidence


class DevError(TypedDict):
    stage: str
    message: str


class NewsGenieState(TypedDict, total=False):
    # Input
    user_query: str
    selected_category: Category

    # Routing
    intent: Intent
    clarification_question: str

    # Outputs / intermediate
    news: NewsBundle
    qa_answer: str
    final_answer: str

    # Diagnostics
    errors: list[DevError]
    used_fallback: bool
    sources_used: list[str]
    debug: dict[str, Any]
