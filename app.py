from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from newsgenie.config import load_settings
from newsgenie.orchestrator.graph import build_graph


def _init():
    load_dotenv()


def main():
    _init()
    settings = load_settings()

    st.set_page_config(page_title="NewsGenie", layout="centered")
    st.title("NewsGenie")
    st.caption("AI-powered news + information assistant (LangGraph + CrewAI)")

    if not settings.openai_api_key:
        st.warning("Missing OPENAI_API_KEY. Add it to .env to enable LLM responses.")

    with st.sidebar:
        st.header("News")
        category = st.selectbox("Category", ["technology", "finance", "sports"], index=0)
        st.caption("Tip: Ask 'latest headlines' for the selected category.")

        st.divider()
        st.subheader("Status")
        st.write(f"Model: `{settings.model}`")
        st.write(f"News API key: {'✅' if settings.news_api_key else '❌'}")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    prompt = st.chat_input("Ask a question or request news updates…")

    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    graph = build_graph(settings)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            state = {
                "user_query": prompt,
                "selected_category": category,
                "errors": [],
                "used_fallback": False,
                "sources_used": [],
                "debug": {},
            }

            try:
                out = graph.invoke(state)
                answer = out.get("final_answer") or out.get("qa_answer") or "No response."
            except Exception as e:
                answer = f"Sorry — I hit an internal error: {e}"

        st.markdown(answer)

        # Minimal transparency in UI (no extra pages)
        show_debug = st.toggle("Show workflow details", value=False)
        if show_debug:
            st.write({
                "used_fallback": out.get("used_fallback") if isinstance(out, dict) else None,
                "sources_used": out.get("sources_used") if isinstance(out, dict) else None,
                "errors": out.get("errors") if isinstance(out, dict) else None,
            })

    st.session_state.messages.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    # Streamlit runs `main()` itself when invoked, but keep this for direct python runs.
    main()
