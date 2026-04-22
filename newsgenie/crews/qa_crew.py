from __future__ import annotations

from crewai import Agent, Crew, Task

from newsgenie.llm import build_crewai_llm
from newsgenie.config import Settings


def build_qa_crew(settings: Settings) -> Crew:
    llm = build_crewai_llm(settings, temperature=0.2)

    researcher = Agent(
        role="Research Assistant",
        goal="Answer user questions accurately, using provided web search snippets when present.",
        backstory=(
            "You answer questions with clear structure, cite sources when snippets/links are provided, "
            "and explicitly call out uncertainty."
        ),
        llm=llm,
        allow_delegation=False,
    )

    composer = Agent(
        role="Answer Composer",
        goal="Compose a concise final answer suitable for a chat UI.",
        backstory=(
            "You produce a direct answer first, then supporting bullets and sources."
        ),
        llm=llm,
        allow_delegation=False,
    )

    answer_task = Task(
        description=(
            "Answer the user query.\n\n"
            "User query: {query}\n\n"
            "If web snippets are provided, use them and include a short Sources section with links.\n"
            "If no snippets are provided, answer from general knowledge but state when the answer may be outdated.\n\n"
            "WEB_SNIPPETS (optional):\n{web_snippets}"
        ),
        expected_output="A draft answer with optional sources.",
        agent=researcher,
    )

    polish_task = Task(
        description=(
            "Polish the draft into this format:\n"
            "- Answer (2-6 sentences)\n"
            "- Key points (2-5 bullets)\n"
            "- Sources (0-5 bullets, each a URL)\n\n"
            "DRAFT:\n{draft}"
        ),
        expected_output="A final formatted answer.",
        agent=composer,
    )

    return Crew(agents=[researcher, composer], tasks=[answer_task, polish_task], verbose=False)
