# Architecture (NewsGenie — LangGraph + CrewAI)

## Components

- **Streamlit UI** (`app.py`)
  - Category selection (technology/finance/sports)
  - Chat input/output
  - Session message history

- **LangGraph Orchestrator** (`newsgenie/orchestrator/graph.py`)
  - Routes requests by intent
  - Applies fallbacks
  - Maintains a single state object per user turn

- **CrewAI crews**
  - News crew: verify → summarize
  - QA crew: research → compose

- **Tools**
  - News API tool (`newsgenie/tools/news_api.py`)
  - Web search tool (`newsgenie/tools/web_search.py`)
  - Credibility heuristics (`newsgenie/tools/credibility.py`)

## Agent count and responsibilities

Recommended agents (5):

1. **Intent Router** (LangGraph node)
2. **News Retrieval** (tool call + normalization)
3. **Web Research** (tool call for snippets)
4. **Credibility Analyst** (CrewAI agent)
5. **Response Composer** (CrewAI agent)

In this implementation:
- Routing is done in LangGraph.
- Multi-agent reasoning is concentrated in CrewAI crews.

## Diagram

```mermaid
flowchart TB
  UI[Streamlit UI\n- category selector\n- chat input\n- session state] --> LG[LangGraph Orchestrator\n(state machine)]

  LG --> C[Intent Classification\nNEWS | QA | HYBRID | CLARIFY]

  C -->|NEWS| N[News Retrieval Tool\n(NewsAPI)]
  C -->|QA| W[Web Search Tool\n(when needed)]
  C -->|HYBRID| N
  C -->|CLARIFY| Q[Clarifying Question]

  N --> H[Credibility Heuristics\n(dedupe + source scoring)]
  H --> NC[CrewAI News Crew\nCredibility Analyst -> News Summarizer]

  W --> QC[CrewAI QA Crew\nResearch Assistant -> Answer Composer]

  NC --> OUT[Final Answer]
  QC --> OUT
  Q --> OUT

  OUT --> UI
```

## Data contracts

- State lives in `newsgenie/orchestrator/state.py`.
- News articles are normalized to a consistent schema to keep the pipeline deterministic.
