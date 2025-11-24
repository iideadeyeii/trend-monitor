"""
RSS Feed Monitor Tool - AutoGen 0.5.7

Monitor and aggregate content from RSS/Atom feeds.
Supports multiple feeds, filtering, and deduplication.
"""

import aiohttp
import asyncio
from typing import Annotated, List, Dict
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


async def fetch_rss_feeds(
    feed_urls: Annotated[List[str], "List of RSS/Atom feed URLs"],
    hours_back: Annotated[int, "Only include items from last N hours"] = 24,
    limit_per_feed: Annotated[int, "Max items per feed"] = 10,
    keywords: Annotated[List[str], "Filter by keywords (optional)"] = None
) -> str:
    """
    Fetch and aggregate content from RSS/Atom feeds

    Args:
        feed_urls: List of RSS/Atom feed URLs to monitor
        hours_back: Only include items published in last N hours
        limit_per_feed: Maximum items to fetch per feed
        keywords: Optional list of keywords to filter items (case-insensitive)

    Returns:
        Formatted string with feed items, titles, links, and metadata

    Example:
        feeds = await fetch_rss_feeds(
            feed_urls=[
                "https://feeds.arstechnica.com/arstechnica/technology-lab",
                "https://www.theverge.com/rss/index.xml",
                "https://techcrunch.com/feed/"
            ],
            hours_back=24,
            limit_per_feed=5,
            keywords=["AI", "machine learning", "GPU"]
        )

    Popular Tech RSS Feeds:
        - Ars Technica: https://feeds.arstechnica.com/arstechnica/technology-lab
        - The Verge: https://www.theverge.com/rss/index.xml
        - TechCrunch: https://techcrunch.com/feed/
        - Wired: https://www.wired.com/feed/rss
        - MIT Tech Review: https://www.technologyreview.com/feed/
        - Hacker News RSS: https://news.ycombinator.com/rss
        - ArXiv CS: http://export.arxiv.org/rss/cs

    No Setup Required:
        RSS feeds are publicly accessible and require no authentication.
    """
    try:
        # Lazy import to avoid requiring feedparser if not used
        try:
            import feedparser
        except ImportError:
            return (
                "❌ Error: feedparser library not installed\n"
                "   Install with: pip install feedparser\n"
                "   Documentation: https://feedparser.readthedocs.io/"
            )

        if not feed_urls or len(feed_urls) == 0:
            return "❌ Error: No feed URLs provided"

        # Calculate time threshold
        time_threshold = datetime.now() - timedelta(hours=hours_back)

        results = []
        results.append(f"# RSS Feed Aggregation\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        results.append(f"**Time Range**: Last {hours_back} hours\n")
        if keywords:
            results.append(f"**Keywords**: {', '.join(keywords)}\n")
        results.append(f"**Feeds**: {len(feed_urls)}\n\n")

        total_items = 0

        for feed_url in feed_urls:
            try:
                # Parse feed
                feed = await asyncio.to_thread(feedparser.parse, feed_url)

                if feed.bozo:
                    results.append(f"\n⚠️ Warning: Error parsing {feed_url}\n")
                    continue

                feed_title = feed.feed.get('title', 'Unknown Feed')
                results.append(f"\n## {feed_title}\n")
                results.append(f"**Source**: {feed_url}\n\n")

                items_added = 0

                for entry in feed.entries[:limit_per_feed * 2]:  # Fetch extra for filtering
                    if items_added >= limit_per_feed:
                        break

                    # Parse publication date
                    pub_date = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        pub_date = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        pub_date = datetime(*entry.updated_parsed[:6])

                    # Filter by time
                    if pub_date and pub_date < time_threshold:
                        continue

                    # Filter by keywords if specified
                    if keywords:
                        title = entry.get('title', '').lower()
                        summary = entry.get('summary', '').lower()
                        content = f"{title} {summary}"

                        if not any(keyword.lower() in content for keyword in keywords):
                            continue

                    items_added += 1
                    total_items += 1

                    # Format item
                    results.append(f"### {items_added}. {entry.get('title', 'No title')}\n")

                    if entry.get('link'):
                        results.append(f"**URL**: {entry['link']}\n")

                    if pub_date:
                        results.append(f"**Published**: {pub_date.strftime('%Y-%m-%d %H:%M')}\n")

                    if entry.get('author'):
                        results.append(f"**Author**: {entry['author']}\n")

                    # Summary/description
                    if entry.get('summary'):
                        summary = entry['summary']
                        # Remove HTML tags
                        import re
                        summary = re.sub('<[^<]+?>', '', summary)
                        preview = summary[:300] + "..." if len(summary) > 300 else summary
                        results.append(f"**Summary**: {preview}\n")

                    # Tags/categories
                    if hasattr(entry, 'tags') and entry.tags:
                        tags = [tag.term for tag in entry.tags[:5]]
                        results.append(f"**Tags**: {', '.join(tags)}\n")

                    results.append("\n")

                if items_added == 0:
                    results.append(f"*No recent items found*\n")

            except Exception as e:
                results.append(f"\n⚠️ Error fetching {feed_url}: {str(e)}\n")
                logger.error(f"RSS feed error for {feed_url}: {e}")

        results.append(f"\n---\n**Total Items**: {total_items}\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching RSS feeds: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_rss_feeds"]
