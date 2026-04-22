from __future__ import annotations

import json
from typing import Literal

from langchain_core.messages import HumanMessage

from newsgenie.config import Settings
from newsgenie.llm import build_langchain_llm, call_chat_completions_url
from newsgenie.orchestrator.state import NewsGenieState, Category, Intent
from newsgenie.tools.credibility import dedupe_articles, score_sources
from newsgenie.tools.news_api import fetch_latest_news
from newsgenie.tools.web_search import web_search
from newsgenie.crews.news_crew import build_news_crew
from newsgenie.crews.qa_crew import build_qa_crew


def _append_error(state: NewsGenieState, stage: str, message: str) -> NewsGenieState:
    errors = list(state.get("errors", []))
    errors.append({"stage": stage, "message": message})
    state["errors"] = errors
    return state


def classify_intent_node(settings: Settings):
    llm = None
    if not settings.openai_chat_completions_url:
        llm = build_langchain_llm(settings, temperature=0.0)

    system = (
        "You are an intent router for an AI news assistant. "
        "Classify the user message into one of: NEWS_REQUEST, GENERAL_QA, HYBRID, CLARIFY. "
        "If the user asks for latest news/updates/headlines OR mentions a category, it's NEWS_REQUEST. "
        "If they ask a question that could be answered without fetching news, it's GENERAL_QA. "
        "If they want both headlines and an explanation, it's HYBRID. "
        "If the request is ambiguous (e.g., 'give me updates' with no category), CLARIFY. "
        "Return JSON only with keys: intent, suggested_category, clarification_question. "
        "suggested_category must be one of: technology, finance, sports, or null."
    )

    def _node(state: NewsGenieState) -> NewsGenieState:
        query = (state.get("user_query") or "").strip()
        category = state.get("selected_category")

        if not query:
            state["intent"] = "CLARIFY"
            state["clarification_question"] = "What would you like to know or which news category do you want (technology/finance/sports)?"
            return state

        # Fast-path rule: if category selected and query contains "news"/"headlines".
        ql = query.lower()
        if category and any(k in ql for k in ["news", "headlines", "updates", "latest"]):
            state["intent"] = "NEWS_REQUEST"
            return state

        msg = HumanMessage(content=f"{system}\n\nUSER: {query}")
        try:
            if settings.openai_chat_completions_url:
                resp = call_chat_completions_url(
                    settings,
                    messages=[{"role": "user", "content": msg.content}],
                    temperature=0.0,
                    timeout_secs=settings.request_timeout_secs,
                )
            else:
                resp = llm.invoke([msg]).content
            data = json.loads(resp)
            intent: Intent = data.get("intent")
            suggested = data.get("suggested_category")
            clarification = data.get("clarification_question")

            if intent not in {"NEWS_REQUEST", "GENERAL_QA", "HYBRID", "CLARIFY"}:
                raise ValueError("Invalid intent")

            state["intent"] = intent
            if not state.get("selected_category") and suggested in {"technology", "finance", "sports"}:
                state["selected_category"] = suggested
            if intent == "CLARIFY" and clarification:
                state["clarification_question"] = str(clarification)
            return state
        except Exception as e:
            _append_error(state, "classify", f"Classifier failed: {e}")
            # Conservative fallback
            state["intent"] = "GENERAL_QA"
            return state

    return _node


def news_node(settings: Settings):
    def _node(state: NewsGenieState) -> NewsGenieState:
        category: Category = state.get("selected_category") or "technology"
        state["selected_category"] = category

        used_fallback = False
        sources_used: list[str] = []

        try:
            articles = fetch_latest_news(settings, category)
            sources_used.append("news_api")
        except Exception as e:
            used_fallback = True
            _append_error(state, "news_api", str(e))
            # Fallback to web search for latest headlines
            query = f"latest {category} news headlines"
            web = web_search(query, max_results=settings.max_articles)
            sources_used.append("web_search")
            articles = [
                {
                    "title": r["title"],
                    "source": "web",
                    "published_at": "",
                    "url": r["url"],
                }
                for r in web
            ]

        articles = dedupe_articles(articles)

        confidence, notes = score_sources([a.get("source", "") for a in articles])

        state["news"] = {
            "category": category,
            "articles": articles,
            "credibility_notes": notes,
            "confidence": confidence,
        }
        state["used_fallback"] = used_fallback
        state["sources_used"] = sources_used
        return state

    return _node


def qa_node(settings: Settings):
    def _node(state: NewsGenieState) -> NewsGenieState:
        query = (state.get("user_query") or "").strip()
        if not query:
            state["qa_answer"] = "Ask me a question, or choose a news category and request headlines."
            return state

        # If the question likely needs freshness, use web search snippets.
        ql = query.lower()
        needs_web = any(k in ql for k in ["today", "latest", "this week", "current", "right now", "price", "score"])
        snippets = []
        sources_used: list[str] = list(state.get("sources_used", []))
        if needs_web:
            try:
                snippets = web_search(query, max_results=5)
                sources_used.append("web_search")
            except Exception as e:
                _append_error(state, "web_search", str(e))

        crew = build_qa_crew(settings)
        inputs = {
            "query": query,
            "web_snippets": snippets,
            "draft": "",
        }

        try:
            result = crew.kickoff(inputs=inputs)
            state["qa_answer"] = str(result)
        except Exception as e:
            _append_error(state, "qa_crew", str(e))
            state["qa_answer"] = "I hit an error while generating the answer. Please try again."

        state["sources_used"] = sources_used
        return state

    return _node


def compose_news_with_crew_node(settings: Settings):
    def _node(state: NewsGenieState) -> NewsGenieState:
        news = state.get("news")
        if not news:
            state["final_answer"] = "No news results available."
            return state

        category = news["category"]
        articles = news["articles"]

        crew = build_news_crew(settings)
        inputs = {
            "category": category,
            "articles": articles,
            "credibility_notes": news.get("credibility_notes", []),
            "red_flags": [],
        }

        try:
            result = crew.kickoff(inputs=inputs)
            state["final_answer"] = str(result)
        except Exception as e:
            _append_error(state, "news_crew", str(e))
            # Fallback to a simple formatter
            lines = [f"Top headlines — {category.title()}:"]
            for a in articles[: settings.max_articles]:
                lines.append(f"- {a['title']} ({a.get('source','')}) — {a['url']}")
            conf = news.get("confidence", "LOW")
            lines.append(f"\nConfidence: {conf}")
            state["final_answer"] = "\n".join(lines)

        return state

    return _node


def compose_hybrid_node(settings: Settings):
    def _node(state: NewsGenieState) -> NewsGenieState:
        parts: list[str] = []
        if state.get("final_answer"):
            parts.append(state["final_answer"])
        if state.get("qa_answer"):
            parts.append("---\n" + state["qa_answer"])
        state["final_answer"] = "\n\n".join([p for p in parts if p.strip()])
        return state

    return _node


def clarify_node():
    def _node(state: NewsGenieState) -> NewsGenieState:
        q = state.get("clarification_question") or "Which news category do you want (technology/finance/sports), or what question should I answer?"
        state["final_answer"] = q
        return state

    return _node
