"""
AI Summarize Tool (Async) - AutoGen 0.5.7

LLM-based text summarization and idea generation using OpenAI.
Converted from synchronous AiSummarizeSkill to async tool format.
"""

import os
from typing import Annotated
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)

# Shared OpenAI client (created on first use)
_openai_client: AsyncOpenAI = None


async def _get_openai_client() -> AsyncOpenAI:
    """Get or create shared OpenAI async client"""
    global _openai_client
    if _openai_client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        _openai_client = AsyncOpenAI(api_key=api_key)
    return _openai_client


async def summarize_text_with_gpt(
    text: Annotated[str, "Long text to summarize"],
    max_tokens: Annotated[int, "Maximum tokens for summary"] = 200,
    model: Annotated[str, "Model to use"] = "gpt-4o-mini"
) -> str:
    """
    Summarize a long text using GPT

    Args:
        text: Long text to summarize
        max_tokens: Maximum tokens for summary (default: 200)
        model: Model to use (default: gpt-4o-mini)

    Returns:
        Summarized text

    Example:
        summary = await summarize_text_with_gpt(long_article, max_tokens=300)
    """
    try:
        client = await _get_openai_client()

        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a concise and helpful summarizer. Create clear, accurate summaries that capture the key points."},
                {"role": "user", "content": f"Summarize the following text:\n\n{text}"}
            ],
            max_tokens=max_tokens,
            temperature=0.7
        )

        summary = response.choices[0].message.content.strip()
        logger.info(f"Summarized {len(text)} chars to {len(summary)} chars")

        return f"Summary:\n{summary}"

    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        return f"❌ Error summarizing text: {str(e)}"


async def generate_ideas_with_gpt(
    prompt: Annotated[str, "Prompt for brainstorming/idea generation"],
    max_tokens: Annotated[int, "Maximum tokens for response"] = 500,
    model: Annotated[str, "Model to use"] = "gpt-4o-mini"
) -> str:
    """
    Brainstorm or generate text ideas with GPT

    Args:
        prompt: Prompt for brainstorming/idea generation
        max_tokens: Maximum tokens for response (default: 500)
        model: Model to use (default: gpt-4o-mini)

    Returns:
        Generated ideas or text

    Example:
        ideas = await generate_ideas_with_gpt("Give me 5 creative names for a coffee shop")
    """
    try:
        client = await _get_openai_client()

        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a creative brainstorming assistant. Provide diverse, innovative, and practical ideas."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.8  # Higher temperature for creativity
        )

        ideas = response.choices[0].message.content.strip()
        logger.info(f"Generated ideas for prompt: {prompt[:50]}...")

        return f"Ideas:\n{ideas}"

    except Exception as e:
        logger.error(f"Idea generation failed: {e}")
        return f"❌ Error generating ideas: {str(e)}"


async def analyze_sentiment_with_gpt(
    text: Annotated[str, "Text to analyze sentiment"],
    model: Annotated[str, "Model to use"] = "gpt-4o-mini"
) -> str:
    """
    Analyze sentiment of text using GPT

    Args:
        text: Text to analyze
        model: Model to use (default: gpt-4o-mini)

    Returns:
        Sentiment analysis result

    Example:
        sentiment = await analyze_sentiment_with_gpt("I love this product! It's amazing!")
    """
    try:
        client = await _get_openai_client()

        response = await client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a sentiment analysis expert. Analyze the sentiment of the given text and provide: (1) Overall sentiment (positive/negative/neutral), (2) Confidence level, (3) Key emotional indicators."
                },
                {"role": "user", "content": f"Analyze the sentiment of this text:\n\n{text}"}
            ],
            max_tokens=300,
            temperature=0.3  # Lower temperature for analytical task
        )

        analysis = response.choices[0].message.content.strip()
        logger.info(f"Analyzed sentiment for {len(text)} chars")

        return f"Sentiment Analysis:\n{analysis}"

    except Exception as e:
        logger.error(f"Sentiment analysis failed: {e}")
        return f"❌ Error analyzing sentiment: {str(e)}"
