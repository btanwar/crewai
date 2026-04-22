# AI Chatbot Design (NewsGenie)

This document describes how NewsGenie manages conversation and differentiates query types.

## Conversation goals

- Provide a **single chat experience** that supports:
  - General questions ("What is X?")
  - News requests ("Latest tech headlines")
  - Hybrid requests ("Give finance headlines and explain why markets moved")

## Session management

- Streamlit stores chat messages in `st.session_state.messages`.
- The LangGraph workflow processes each user turn with a state object that includes:
  - `user_query`
  - `selected_category` (technology/finance/sports)
  - `intent` (computed)
  - outputs (`news`, `qa_answer`, `final_answer`)

## Query differentiation (intent routing)

NewsGenie classifies each user message into one of:

- `NEWS_REQUEST`
  - user asks for latest news/headlines/updates
  - user references a category or current events
- `GENERAL_QA`
  - user asks a general question that can be answered without news
- `HYBRID`
  - user wants headlines AND explanation/analysis
- `CLARIFY`
  - user request is ambiguous (missing category or missing question)

### Examples

- "Latest news" → `CLARIFY` (ask category)
- "Latest tech headlines" → `NEWS_REQUEST`
- "What is inflation?" → `GENERAL_QA`
- "Give finance headlines and explain the market move" → `HYBRID`

## Response style guidelines

- Be **concise and structured**.
- For news:
  - "Top headlines" (bullets)
  - "Why it matters" (bullets)
  - "Confidence & caveats" (bullets)
  - "Sources" (links)
- For Q&A:
  - "Answer" (short)
  - "Key points" (bullets)
  - "Sources" (if web snippets used)

## Safety and misinformation-aware behavior

NewsGenie is conservative:
- If results are single-source or untrusted, it marks **low confidence**.
- It avoids strong claims when evidence is limited.
- It prefers corroborated items (multiple sources) when available.
