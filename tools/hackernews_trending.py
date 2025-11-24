"""
Hacker News Trending Tool - AutoGen 0.5.7

Fetch trending stories from Hacker News using the official Firebase API.
No API key required - completely free and open.

Documentation: https://github.com/HackerNews/API
"""

import aiohttp
import asyncio
from typing import Annotated, List, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Hacker News API endpoints
HN_API_BASE = "https://hacker-news.firebaseio.com/v0"
HN_ITEM_URL = f"{HN_API_BASE}/item"
HN_TOP_STORIES = f"{HN_API_BASE}/topstories.json"
HN_NEW_STORIES = f"{HN_API_BASE}/newstories.json"
HN_BEST_STORIES = f"{HN_API_BASE}/beststories.json"
HN_ASK_STORIES = f"{HN_API_BASE}/askstories.json"
HN_SHOW_STORIES = f"{HN_API_BASE}/showstories.json"
HN_JOB_STORIES = f"{HN_API_BASE}/jobstories.json"


async def fetch_hackernews_trending(
    story_type: Annotated[str, "Story type: top, new, best, ask, show, job"] = "top",
    limit: Annotated[int, "Number of stories to fetch"] = 10,
    min_score: Annotated[int, "Minimum score (points)"] = 50
) -> str:
    """
    Fetch trending stories from Hacker News

    Args:
        story_type: Type of stories to fetch (top/new/best/ask/show/job)
        limit: Number of stories to fetch (max: 500)
        min_score: Minimum score (points) to include story

    Returns:
        Formatted string with story titles, scores, URLs, and metadata

    Example:
        trends = await fetch_hackernews_trending(
            story_type="top",
            limit=20,
            min_score=100
        )

    No Setup Required:
        Hacker News API is completely free and requires no authentication!
    """
    try:
        # Map story type to API endpoint
        endpoints = {
            "top": HN_TOP_STORIES,
            "new": HN_NEW_STORIES,
            "best": HN_BEST_STORIES,
            "ask": HN_ASK_STORIES,
            "show": HN_SHOW_STORIES,
            "job": HN_JOB_STORIES
        }

        if story_type not in endpoints:
            return (
                f"❌ Error: Invalid story_type '{story_type}'\n"
                f"   Valid types: {', '.join(endpoints.keys())}"
            )

        endpoint = endpoints[story_type]

        async with aiohttp.ClientSession() as session:
            # Fetch story IDs
            async with session.get(endpoint) as response:
                if response.status != 200:
                    return f"❌ Error: Failed to fetch story IDs (HTTP {response.status})"

                story_ids = await response.json()

            # Limit to requested number
            story_ids = story_ids[:min(limit * 2, 500)]  # Fetch extra in case of filtering

            # Fetch story details
            stories = []
            for story_id in story_ids:
                if len(stories) >= limit:
                    break

                try:
                    async with session.get(f"{HN_ITEM_URL}/{story_id}.json") as response:
                        if response.status == 200:
                            story = await response.json()

                            # Filter by minimum score
                            if story and story.get("score", 0) >= min_score:
                                stories.append(story)

                except Exception as e:
                    logger.warning(f"Error fetching story {story_id}: {e}")
                    continue

            # Format results
            results = []
            results.append(f"# Hacker News {story_type.capitalize()} Stories\n")
            results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            results.append(f"**Min Score**: {min_score} points\n")
            results.append(f"**Stories Found**: {len(stories)}\n\n")

            for idx, story in enumerate(stories, 1):
                results.append(f"\n## {idx}. {story.get('title', 'No title')}\n")
                results.append(f"**Score**: {story.get('score', 0)} points | **Comments**: {story.get('descendants', 0)}\n")
                results.append(f"**Author**: {story.get('by', 'unknown')}\n")

                # Story URL or HN discussion
                if story.get('url'):
                    results.append(f"**URL**: {story['url']}\n")
                results.append(f"**Discussion**: https://news.ycombinator.com/item?id={story['id']}\n")

                # Story metadata
                if story.get('time'):
                    timestamp = datetime.fromtimestamp(story['time']).strftime('%Y-%m-%d %H:%M')
                    results.append(f"**Posted**: {timestamp}\n")

                # Story type indicators
                if story.get('type') == 'job':
                    results.append("**Type**: Job Posting\n")
                elif story.get('type') == 'poll':
                    results.append("**Type**: Poll\n")

                # Story text (for Ask HN, Show HN, etc.)
                if story.get('text'):
                    preview = story['text'][:200] + "..." if len(story['text']) > 200 else story['text']
                    # Remove HTML tags for preview
                    import re
                    preview = re.sub('<[^<]+?>', '', preview)
                    results.append(f"**Preview**: {preview}\n")

            if len(stories) == 0:
                results.append(f"\n*No stories found above {min_score} points threshold*\n")

            return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching Hacker News trends: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_hackernews_trending"]
