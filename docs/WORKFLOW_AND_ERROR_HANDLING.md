# Workflow and Error Handling (NewsGenie)

This document describes the end-to-end processing flow, API integration, and fallback mechanisms.

## High-level workflow

1. **User input** in Streamlit (query + selected category)
2. **LangGraph orchestration** routes the request:
   - Classify intent: `NEWS_REQUEST` / `GENERAL_QA` / `HYBRID` / `CLARIFY`
3. Run the appropriate branch:
   - **News branch**: News API → credibility checks → CrewAI summarization
   - **Q&A branch**: optional web search → CrewAI answer composition
   - **Hybrid**: News branch then Q&A branch, merged into one response
4. Return a structured response to UI

## API integration

### Real-time news API (primary)

- Provider: NewsAPI.org (`/v2/everything`)
- Inputs:
  - category keyword query
  - timeframe (last ~2 days)
  - language = English
- Output: normalized articles `{title, source, published_at, url}`

### Web search tool (fallback)

- Provider: DuckDuckGo via `duckduckgo-search` (no key required)
- Used when:
  - News API key is missing
  - News API fails (rate limit, network error)
  - Q&A needs freshness ("today", "latest", "right now")

## Fallback mechanisms

### News retrieval fallbacks

- If `NEWS_API_KEY` missing → use web search query `latest {category} news headlines`
- If News API returns error → use web search fallback
- If both return empty → respond with:
  - "No results found" + suggestion to try another category or refine query

### LLM / agent failures

- If CrewAI fails at runtime:
  - fallback to a simple formatter that lists the top article titles + links

## Error handling strategy

Errors are captured in state under `errors: [{stage, message}]`.

Typical error cases:
- Missing `OPENAI_API_KEY` → UI warns; model calls may fail (user can still see warnings)
- Missing `NEWS_API_KEY` → news falls back to web search
- News API 4xx/5xx → fallback to web search
- Network timeouts → fallback (where applicable) + user-visible message

## Performance optimizations (simple, course-friendly)

- Limit results (`NEWSGENIE_MAX_ARTICLES`, default 6)
- Keep prompts structured and short
- Use minimal routing and short agent chains

## Observability

UI optionally displays "workflow details":
- `sources_used`
- whether fallback was used
- errors list
