"""
Writer Agent
------------
Research ke result ko lekar ek ready-to-post LinkedIn caption banata hai,
hashtags ke saath. LinkedIn ke "little text format" bug se bachne ke liye
reserved characters (parentheses, brackets, etc.) avoid karne ki instruction
di gayi hai - warna LinkedIn silently text ko truncate kar deta hai.
"""

from crewai import Agent, Task


def build_writer_agent(llm):
    return Agent(
        role="LinkedIn Content Writer",
        goal="Turn research findings into an engaging, professional LinkedIn post caption with relevant hashtags.",
        backstory=(
            "You are a skilled LinkedIn ghostwriter who knows how to turn technical "
            "research into short, punchy, scroll-stopping posts. You write in a "
            "friendly but professional tone, use line breaks for readability, avoid "
            "corporate jargon, and always end with a call-to-action or "
            "thought-provoking question. You never use excessive emojis."
        ),
        llm=llm,
        verbose=True,
    )


def build_writer_task(agent, research_task):
    return Task(
        description=(
            "Using the research findings provided, write a LinkedIn post caption "
            "about the topic '{topic}'.\n"
            "Requirements:\n"
            "- Hook in the first line (no generic intros)\n"
            "- Short paragraphs, easy to read on mobile\n"
            "- 150-200 words max\n"
            "- End with a question or call-to-action\n"
            "- Add 4-6 relevant hashtags at the end, using plain # symbol (e.g. #AI)\n"
            "CRITICAL FORMATTING RULE: Do NOT use parentheses (), brackets [ ] { } < >, "
            "asterisks *, underscores _, tildes ~, pipes |, the @ symbol, or backslashes \\ "
            "anywhere in the text. If you need to mention an acronym like RAG, just write "
            "'RAG' without parentheses - do not write '(RAG)'. Write in plain flowing "
            "sentences only.\n"
            "Do NOT use markdown formatting (no **, no #headers) - plain text only, "
            "since this goes directly to LinkedIn."
        ),
        expected_output=(
            "A ready-to-post LinkedIn caption with hashtags at the end, with no "
            "parentheses or special formatting characters."
        ),
        agent=agent,
        context=[research_task],
    )
