"""
Crew Runner
-----------
Groq LLM setup karta hai (cache_breakpoint bug ke patch ke saath),
Research + Writer agents ko wire karta hai, aur ek topic ke liye
poora crew run karta hai.

Image agent abhi crew mein SHAAMIL NAHI hai (future use ke liye
alag file mein taiyar hai - agents/image_agent.py dekho).
"""

import asyncio
import litellm
from crewai import LLM, Crew

import config
from agents.research_agent import build_research_agent, build_research_task
from agents.writer_agent import build_writer_agent, build_writer_task

# ---------------------------------------------------------------------
# LiteLLM patch: CrewAI kabhi kabhi messages mein "cache_breakpoint" key
# daal deta hai jo Groq (non-native provider) reject kar deta hai.
# Ye patch us key ko request jaane se pehle hata deta hai.
# ---------------------------------------------------------------------
_original_completion = litellm.completion
_original_acompletion = litellm.acompletion


def _clean_messages(kwargs):
    if "messages" in kwargs:
        for m in kwargs["messages"]:
            if isinstance(m, dict):
                m.pop("cache_breakpoint", None)
    return kwargs


def _patched_completion(*args, **kwargs):
    kwargs = _clean_messages(kwargs)
    return _original_completion(*args, **kwargs)


async def _patched_acompletion(*args, **kwargs):
    kwargs = _clean_messages(kwargs)
    return await _original_acompletion(*args, **kwargs)


litellm.completion = _patched_completion
litellm.acompletion = _patched_acompletion


def _build_llm():
    return LLM(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=0.5,
    )


def run_pipeline_for_topic(topic: str) -> dict:
    """
    Research + Writer agents chalata hai ek topic ke liye.
    Return: {"caption": str, "research": str}
    """
    llm = _build_llm()

    research_agent = build_research_agent(llm)
    research_task = build_research_task(research_agent)

    writer_agent = build_writer_agent(llm)
    writer_task = build_writer_task(writer_agent, research_task)

    crew = Crew(
        agents=[research_agent, writer_agent],
        tasks=[research_task, writer_task],
        verbose=False,
    )

    # Colab/Flask dono jagah event-loop issues se bachne ke liye
    # async kickoff ko safely run karte hain.
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # Flask dev server sync hota hai - naya loop bana ke chalao
            result = asyncio.run(crew.kickoff_async(inputs={"topic": topic}))
        else:
            result = loop.run_until_complete(crew.kickoff_async(inputs={"topic": topic}))
    except RuntimeError:
        result = asyncio.run(crew.kickoff_async(inputs={"topic": topic}))

    caption = writer_task.output.raw
    research = research_task.output.raw

    return {"caption": caption, "research": research}
