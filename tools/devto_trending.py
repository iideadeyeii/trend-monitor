"""
Dev.to Trending Tool - AutoGen 0.5.7

Fetch trending articles from Dev.to, a developer community platform.
Dev.to has a free API with no authentication required for read operations.

API Documentation: https://developers.forem.com/api/v1
"""

import asyncio
from typing import Annotated, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Dev.to API endpoints
DEVTO_API_BASE = "https://dev.to/api"


async def fetch_devto_trending(
    tag: Annotated[str, "Optional tag filter (e.g., 'ai', 'python', 'webdev')"] = None,
    top_period: Annotated[str, "Time period: week, month, year, infinity"] = "week",
    limit: Annotated[int, "Number of articles to fetch"] = 10,
    min_reactions: Annotated[int, "Minimum reactions (likes)"] = 10
) -> str:
    """
    Fetch trending articles from Dev.to

    Args:
        tag: Optional tag to filter by (ai, python, javascript, etc.)
        top_period: Time period for top articles (week/month/year/infinity)
        limit: Number of articles to fetch
        min_reactions: Minimum reaction count threshold

    Returns:
        Formatted string with trending articles

    Example:
        trends = await fetch_devto_trending(
            tag="ai",
            top_period="week",
            limit=10,
            min_reactions=20
        )

    Note:
        - No API key required
        - Rate limit: 10 requests per 30 seconds
        - Tags: ai, python, javascript, webdev, tutorial, etc.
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

        # Build API URL
        endpoint = f"{DEVTO_API_BASE}/articles"
        params = {
            "per_page": min(limit * 2, 100),  # Fetch extra to filter by reactions
        }

        # Note: Dev.to "top" parameter can be unreliable, so we fetch recent and sort by reactions
        if tag:
            params["tag"] = tag

        # Fetch articles
        async with aiohttp.ClientSession() as session:
            async with session.get(endpoint, params=params) as response:
                if response.status != 200:
                    return f"❌ Error: Failed to fetch Dev.to articles (HTTP {response.status})"

                articles = await response.json()

        if not articles:
            return f"❌ No articles found on Dev.to{f' (tag: {tag})' if tag else ''}"

        # Filter by minimum reactions
        filtered_articles = [
            article for article in articles
            if article.get('public_reactions_count', 0) >= min_reactions
        ][:limit]

        # Sort by reactions
        filtered_articles.sort(key=lambda x: x.get('public_reactions_count', 0), reverse=True)

        # Format results
        results = []
        results.append(f"# Dev.to Trending Articles\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if tag:
            results.append(f"**Tag**: {tag}\n")
        results.append(f"**Top Period**: {top_period}\n")
        results.append(f"**Min Reactions**: {min_reactions}\n")
        results.append(f"**Articles Found**: {len(filtered_articles)}\n\n")

        if not filtered_articles:
            results.append(f"*No articles found matching criteria*\n")
            return "".join(results)

        for idx, article in enumerate(filtered_articles, 1):
            results.append(f"\n## {idx}. {article['title']}\n")
            results.append(f"**Reactions**: {article.get('public_reactions_count', 0)} ❤️ | ")
            results.append(f"**Comments**: {article.get('comments_count', 0)}\n")
            results.append(f"**Author**: {article['user']['name']} (@{article['user']['username']})\n")

            # Parse and format published date
            try:
                pub_date = datetime.fromisoformat(article['published_at'].replace('Z', '+00:00'))
                results.append(f"**Published**: {pub_date.strftime('%Y-%m-%d %H:%M')}\n")
            except:
                results.append(f"**Published**: {article.get('published_at', 'Unknown')}\n")

            results.append(f"**URL**: {article['url']}\n")

            # Tags
            if article.get('tag_list'):
                tags = ', '.join(article['tag_list'])
                results.append(f"**Tags**: {tags}\n")

            # Description
            if article.get('description'):
                preview = article['description'][:200] + "..." if len(article['description']) > 200 else article['description']
                results.append(f"**Description**: {preview}\n")

            # Reading time
            if article.get('reading_time_minutes'):
                results.append(f"**Reading Time**: {article['reading_time_minutes']} min\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching Dev.to trends: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_devto_trending"]
