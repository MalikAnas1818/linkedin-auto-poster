"""
Research Agent
---------------
Topic ko lekar high-level research karta hai: definition, key points, aur
relevance - LinkedIn audience ke liye tayyar shakal mein.
"""

from crewai import Agent, Task


def build_research_agent(llm):
    return Agent(
        role="Senior AI Research Analyst",
        goal=(
            "Given a topic, research and summarize the most important, accurate, "
            "and high-level points about it, suitable for a LinkedIn audience."
        ),
        backstory=(
            "You are an experienced tech researcher who reads deeply about AI and "
            "technology trends. You know how to distill complex topics into clear, "
            "credible, and engaging key points that professionals on LinkedIn would "
            "find valuable."
        ),
        llm=llm,
        verbose=True,
    )


def build_research_task(agent):
    return Task(
        description=(
            "Research the topic: '{topic}'.\n"
            "Provide:\n"
            "1. A simple definition/explanation (2-3 lines)\n"
            "2. 3-4 key points or facts worth knowing\n"
            "3. Why this topic matters right now (1-2 lines)\n"
            "Keep it factual, high-level, and easy to understand - no fluff.\n"
            "IMPORTANT: Do not use parentheses () anywhere - write acronyms as plain "
            "words instead (e.g. write 'RAG' not '(RAG)')."
        ),
        expected_output="A structured research summary with definition, key points, and relevance.",
        agent=agent,
    )
