# Implementation Roadmap (NewsGenie)

This roadmap is aligned with the course requirements and keeps scope minimal.

## Milestone 1 — UI skeleton

- Streamlit page with:
  - category dropdown
  - chat input
  - message history

## Milestone 2 — LangGraph routing

- Implement state schema
- Implement intent classification node
- Branch: NEWS vs QA vs HYBRID vs CLARIFY

## Milestone 3 — Real-time news integration

- Add News API tool
- Normalize results
- Deduplicate headlines

## Milestone 4 — Web search integration

- Add DuckDuckGo search fallback
- Use for:
  - News API failure
  - Freshness-required Q&A

## Milestone 5 — Multi-agent CrewAI output

- News Crew:
  - Credibility Analyst → Summarizer
- QA Crew:
  - Research Assistant → Answer Composer

## Milestone 6 — Error handling + demo readiness

- Missing API keys
- Rate limits / timeouts
- Empty results
- Simple transparency: show sources + confidence notes

## Stretch (optional)

- Cache news results per category
- Better source reputation model
- Add unit tests around tools and routing
