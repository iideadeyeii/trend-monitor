"""
X Trends via Grok - AutoGen 0.5.7

Fetch trending topics from X (Twitter) using xAI's Grok API.
Grok has real-time access to X/Twitter data, providing a cost-effective
alternative to the expensive X API ($100/month).

SECURITY NOTE: Uses environment variable for xAI API key.
"""

import os
import asyncio
from typing import Annotated, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Get API credentials from environment
XAI_API_KEY = os.getenv("XAI_API_KEY")
XAI_BASE_URL = os.getenv("XAI_BASE_URL", "https://api.x.ai/v1")


async def fetch_x_trends_via_grok(
    topic: Annotated[str, "Topic to search for (e.g., 'AI', 'machine learning', 'tech news')"] = None,
    time_period: Annotated[str, "Time period: today, this week, trending now"] = "today",
    result_count: Annotated[int, "Number of trending items to return"] = 10,
    include_metrics: Annotated[bool, "Include engagement metrics (likes, retweets)"] = True
) -> str:
    """
    Fetch trending content from X (Twitter) using Grok's real-time access

    Args:
        topic: Topic to search for (optional, e.g., "AI", "machine learning")
        time_period: Time window ("today", "this week", "trending now")
        result_count: Number of trending items to return
        include_metrics: Include engagement metrics (likes, retweets, views)

    Returns:
        Formatted string with trending X content

    Example:
        trends = await fetch_x_trends_via_grok(
            topic="artificial intelligence",
            time_period="today",
            result_count=10,
            include_metrics=True
        )

    Setup:
        1. Get xAI API key: https://console.x.ai/
        2. Set environment variable:
           export XAI_API_KEY='xai-your-api-key-here'

    Note:
        - Uses xAI API (not X API directly)
        - Grok has real-time access to X/Twitter
        - Much more cost-effective than X API ($100/month)
    """
    try:
        # Lazy import
        try:
            import aiohttp
        except ImportError:
            return (
                "❌ Error: aiohttp library not installed\n"
                "   Install with: pip install aiohttp\n"
            )

        # Check for API key
        if not XAI_API_KEY:
            return (
                "❌ Error: xAI API key not set\n"
                "   Required environment variable:\n"
                "   - XAI_API_KEY\n\n"
                "   Get API key at: https://console.x.ai/\n"
                "   Set with: export XAI_API_KEY='xai-your-key-here'"
            )

        # Build query prompt for Grok
        if topic:
            query = f"What are the top {result_count} trending posts about '{topic}' on X (Twitter) {time_period}?"
        else:
            query = f"What are the top {result_count} overall trending topics on X (Twitter) {time_period}?"

        if include_metrics:
            query += " Include engagement metrics (likes, retweets, views) for each post."

        query += " Format the response as a structured list with: title/topic, author, engagement metrics, and URL if available."

        # Prepare API request
        headers = {
            "Authorization": f"Bearer {XAI_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "grok-3",  # Latest model (grok-beta deprecated 2025-09-15)
            "messages": [
                {
                    "role": "system",
                    "content": "You are Grok, with real-time access to X (Twitter) data. Provide accurate, current trending information with specific examples and metrics."
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            "temperature": 0.3,
            "max_tokens": 2000
        }

        # Make API request
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{XAI_BASE_URL}/chat/completions",
                headers=headers,
                json=payload
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    return f"❌ Error: xAI API request failed (HTTP {response.status})\n{error_text}"

                data = await response.json()

        # Extract Grok's response
        if not data.get("choices") or len(data["choices"]) == 0:
            return "❌ Error: No response from Grok"

        grok_response = data["choices"][0]["message"]["content"]

        # Format results
        results = []
        results.append(f"# X (Twitter) Trends via Grok\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if topic:
            results.append(f"**Topic**: {topic}\n")
        results.append(f"**Time Period**: {time_period}\n")
        results.append(f"**Source**: xAI Grok (real-time X access)\n\n")

        results.append("---\n\n")
        results.append(grok_response)
        results.append("\n\n---\n")
        results.append(f"\n*Note: Data sourced via Grok's real-time access to X (Twitter)*\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching X trends via Grok: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_x_trends_via_grok"]
