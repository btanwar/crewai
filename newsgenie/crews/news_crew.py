from __future__ import annotations

from crewai import Agent, Crew, Task

from newsgenie.llm import build_crewai_llm
from newsgenie.config import Settings


def build_news_crew(settings: Settings) -> Crew:
    llm = build_crewai_llm(settings, temperature=0.2)

    verifier = Agent(
        role="Credibility Analyst",
        goal="Detect low-quality or misleading news and provide credibility notes.",
        backstory=(
            "You review news items, look for sensational framing, lack of attribution, "
            "and missing corroboration. You produce cautious credibility notes."
        ),
        llm=llm,
        allow_delegation=False,
    )

    summarizer = Agent(
        role="News Summarizer",
        goal="Summarize the key headlines clearly and concisely.",
        backstory=(
            "You write crisp summaries of multiple articles, highlight why it matters, "
            "and keep language neutral."
        ),
        llm=llm,
        allow_delegation=False,
    )

    verify_task = Task(
        description=(
            "Given the list of articles (title, source, url, published_at), produce:\n"
            "1) credibility_notes: 3-6 short bullets\n"
            "2) red_flags: list of titles that look suspicious (if any)\n"
            "Be conservative and avoid strong claims without evidence.\n\n"
            "ARTICLES:\n{articles}"
        ),
        expected_output=(
            "JSON-like text with keys: credibility_notes (list of strings), red_flags (list of titles)."
        ),
        agent=verifier,
    )

    summary_task = Task(
        description=(
            "Write a user-ready response for category '{category}'.\n"
            "Include sections:\n"
            "- Top headlines (bullets with source + link)\n"
            "- Why it matters (2-4 bullets)\n"
            "- Confidence & caveats (1-3 bullets)\n\n"
            "Use the provided credibility notes and remove any red-flag titles if instructed.\n\n"
            "ARTICLES:\n{articles}\n\n"
            "CREDIBILITY_NOTES:\n{credibility_notes}\n\n"
            "RED_FLAGS:\n{red_flags}"
        ),
        expected_output="A formatted markdown response for the user.",
        agent=summarizer,
    )

    return Crew(
        agents=[verifier, summarizer],
        tasks=[verify_task, summary_task],
        verbose=False,
    )
