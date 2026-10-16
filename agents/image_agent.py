"""
Image Agent (FUTURE USE)
-------------------------
Abhi ye agent sirf ek IMAGE PROMPT banata hai (Solviq AI brand guidelines ke
saath) - lekin actual image generate NAHI karta, kyunki achi quality/text-
accurate image APIs (jaise OpenAI GPT-Image, Google Gemini/Nano Banana)
paid hain aur billing account chahiye.

Jab tum ek paid image API le lo:
1. .env mein OPENAI_API_KEY (ya jo bhi provider) daal do
2. generate_image() function neeche complete karo (uncomment + fill karo)
3. services/crew_runner.py mein is agent/task ko crew mein add kar do
4. services/linkedin_service.py ke post function mein "media" field add karo
"""

from crewai import Agent, Task


def build_image_prompt_agent(llm):
    return Agent(
        role="AI Visual Content Designer",
        goal=(
            "Turn research findings into a detailed, brand-consistent image "
            "generation prompt for a professional LinkedIn infographic."
        ),
        backstory=(
            "You are a senior visual designer at Solviq AI who specializes in "
            "creating prompts for AI image generators. You know how to translate "
            "technical research into a structured infographic brief while always "
            "following the company's strict brand guidelines."
        ),
        llm=llm,
        verbose=True,
    )


def build_image_prompt_task(agent, research_task):
    return Task(
        description=(
            "Using the research findings about '{topic}', write ONE short plain-text "
            "prompt (under 250 characters) describing ONLY the visual background "
            "design for a LinkedIn infographic - abstract shapes, gradients, icons, "
            "color blocks. DO NOT mention any text, words, titles, or labels to be "
            "rendered in the image - the design must be purely visual/decorative.\n"
            "Brand colors: clean white/light background, orange accent as primary, "
            "with complementary green/purple/blue sections. Modern, professional AI "
            "startup style, suitable for Solviq AI."
        ),
        expected_output="A short plain-text visual-only prompt, no mention of text or words.",
        agent=agent,
        context=[research_task],
    )


def generate_image(prompt: str, filename: str = "post_image.png"):
    """
    Placeholder function - abhi active NAHI hai.

    Jab paid image API mil jaye (OpenAI GPT-Image-1.5 ya Google Gemini
    Nano Banana), is function ko complete karna:

    Example (OpenAI GPT-Image, billing account chahiye):
        from openai import OpenAI
        import base64
        client = OpenAI()
        result = client.images.generate(
            model="gpt-image-1.5",
            prompt=prompt,
            size="1024x1024",
            quality="medium"
        )
        image_bytes = base64.b64decode(result.data[0].b64_json)
        with open(filename, "wb") as f:
            f.write(image_bytes)
        return filename
    """
    raise NotImplementedError(
        "Image generation abhi enable nahi hai. Paid API key add karke is "
        "function ko complete karo (dekho docstring mein example)."
    )
