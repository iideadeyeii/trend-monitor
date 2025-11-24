"""
Lobste.rs Trending Tool - AutoGen 0.5.7

Fetch trending stories from Lobste.rs (lobste.rs), a computing-focused community.
Lobste.rs is a Hacker News alternative with strict moderation and tech focus.

Uses RSS feed - no authentication required.
"""

import asyncio
from typing import Annotated, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


async def fetch_lobsters_trending(
    filter_tag: Annotated[str, "Optional tag filter (e.g., 'ai', 'python', 'security')"] = None,
    hours_back: Annotated[int, "How many hours back to look"] = 24,
    min_score: Annotated[int, "Minimum score (upvotes)"] = 5
) -> str:
    """
    Fetch trending stories from Lobste.rs

    Args:
        filter_tag: Optional tag to filter by (ai, python, security, etc.)
        hours_back: Time window in hours (default: 24)
        min_score: Minimum score threshold (default: 5)

    Returns:
        Formatted string with trending stories

    Example:
        trends = await fetch_lobsters_trending(
            filter_tag="ai",
            hours_back=24,
            min_score=10
        )

    Note:
        - Lobste.rs RSS feeds: https://lobste.rs/rss
        - Tagged feeds: https://lobste.rs/t/{tag}.rss
        - No authentication required
    """
    try:
        # Lazy import
        try:
            import feedparser
            import aiohttp
        except ImportError:
            return (
                "❌ Error: feedparser library not installed\n"
                "   Install with: pip install feedparser aiohttp\n"
            )

        # Build RSS URL
        if filter_tag:
            rss_url = f"https://lobste.rs/t/{filter_tag}.rss"
        else:
            rss_url = "https://lobste.rs/rss"

        # Fetch RSS feed
        async with aiohttp.ClientSession() as session:
            async with session.get(rss_url) as response:
                if response.status != 200:
                    return f"❌ Error: Failed to fetch Lobste.rs feed (HTTP {response.status})"

                feed_content = await response.text()

        # Parse feed
        feed = feedparser.parse(feed_content)

        if not feed.entries:
            return f"❌ No stories found on Lobste.rs{f' (tag: {filter_tag})' if filter_tag else ''}"

        # Filter by time and score
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        filtered_stories = []

        for entry in feed.entries:
            # Parse published time
            try:
                pub_time = datetime(*entry.published_parsed[:6])
            except:
                pub_time = datetime.now()

            # Check time window
            if pub_time < cutoff_time:
                continue

            # Extract score from title (format: "Title (score: 42)")
            score = 0
            if 'title' in entry:
                import re
                score_match = re.search(r'\((\d+)\s+points?', entry.title)
                if score_match:
                    score = int(score_match.group(1))

            # Check minimum score
            if score < min_score:
                continue

            filtered_stories.append({
                'title': entry.title,
                'link': entry.link,
                'score': score,
                'published': pub_time,
                'author': entry.get('author', 'Unknown'),
                'summary': entry.get('summary', '')
            })

        # Sort by score
        filtered_stories.sort(key=lambda x: x['score'], reverse=True)

        # Format results
        results = []
        results.append(f"# Lobste.rs Trending Stories\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if filter_tag:
            results.append(f"**Tag**: {filter_tag}\n")
        results.append(f"**Time Window**: Last {hours_back} hours\n")
        results.append(f"**Min Score**: {min_score}\n")
        results.append(f"**Stories Found**: {len(filtered_stories)}\n\n")

        if not filtered_stories:
            results.append(f"*No stories found matching criteria*\n")
            return "".join(results)

        for idx, story in enumerate(filtered_stories, 1):
            results.append(f"\n## {idx}. {story['title']}\n")
            results.append(f"**Score**: {story['score']} points\n")
            results.append(f"**Author**: {story['author']}\n")
            results.append(f"**Published**: {story['published'].strftime('%Y-%m-%d %H:%M')}\n")
            results.append(f"**URL**: {story['link']}\n")

            if story['summary']:
                # Clean HTML tags from summary
                import re
                clean_summary = re.sub(r'<[^>]+>', '', story['summary'])
                preview = clean_summary[:200] + "..." if len(clean_summary) > 200 else clean_summary
                results.append(f"**Summary**: {preview}\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching Lobste.rs trends: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_lobsters_trending"]
