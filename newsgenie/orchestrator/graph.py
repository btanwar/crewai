from __future__ import annotations

from langgraph.graph import StateGraph, END

from newsgenie.config import Settings
from newsgenie.orchestrator.state import NewsGenieState
from newsgenie.orchestrator.nodes import (
    classify_intent_node,
    news_node,
    qa_node,
    compose_news_with_crew_node,
    compose_hybrid_node,
    clarify_node,
)


def build_graph(settings: Settings):
    g = StateGraph(NewsGenieState)

    g.add_node("classify", classify_intent_node(settings))
    g.add_node("fetch_news", news_node(settings))
    g.add_node("qa", qa_node(settings))
    g.add_node("compose_news", compose_news_with_crew_node(settings))
    g.add_node("compose_hybrid", compose_hybrid_node(settings))
    g.add_node("clarify", clarify_node())

    g.set_entry_point("classify")

    def route(state: NewsGenieState) -> str:
        intent = state.get("intent")
        if intent == "NEWS_REQUEST":
            return "fetch_news"
        if intent == "GENERAL_QA":
            return "qa"
        if intent == "HYBRID":
            return "fetch_news"
        return "clarify"

    g.add_conditional_edges(
        "classify",
        route,
        {
            "fetch_news": "fetch_news",
            "qa": "qa",
            "clarify": "clarify",
        },
    )

    # News branch
    g.add_edge("fetch_news", "compose_news")

    # After composing news, if hybrid then also run QA.
    def after_news(state: NewsGenieState) -> str:
        return "qa" if state.get("intent") == "HYBRID" else END

    g.add_conditional_edges(
        "compose_news",
        after_news,
        {"qa": "qa", END: END},
    )

    # QA branch: if hybrid, merge with news output
    def after_qa(state: NewsGenieState) -> str:
        return "compose_hybrid" if state.get("intent") == "HYBRID" else END

    g.add_conditional_edges(
        "qa",
        after_qa,
        {"compose_hybrid": "compose_hybrid", END: END},
    )

    g.add_edge("compose_hybrid", END)
    g.add_edge("clarify", END)

    return g.compile()
