"""
Reddit Trending Tool - AutoGen 0.5.7

Fetch trending posts from Reddit using PRAW (Python Reddit API Wrapper).
Supports multiple subreddits, time ranges, and filtering options.

SECURITY NOTE: Uses environment variables for API credentials.
"""

import os
import asyncio
from typing import Annotated, List, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Get API credentials from environment
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "TrendMonitor/1.0")


async def fetch_reddit_trending(
    subreddits: Annotated[List[str], "List of subreddit names (without r/)"] = None,
    time_filter: Annotated[str, "Time filter: hour, day, week, month, year, all"] = "day",
    limit: Annotated[int, "Number of posts to fetch per subreddit"] = 10,
    min_score: Annotated[int, "Minimum upvote score"] = 100
) -> str:
    """
    Fetch trending posts from Reddit subreddits

    Args:
        subreddits: List of subreddit names (default: ['all', 'popular'])
        time_filter: Time range for top posts (hour/day/week/month/year/all)
        limit: Number of posts to fetch per subreddit
        min_score: Minimum upvote score to include post

    Returns:
        Formatted string with trending posts, scores, and metadata

    Example:
        trends = await fetch_reddit_trending(
            subreddits=["technology", "programming"],
            time_filter="day",
            limit=5,
            min_score=500
        )

    Setup:
        1. Create Reddit app: https://www.reddit.com/prefs/apps
        2. Set environment variables:
           - REDDIT_CLIENT_ID: Your app client ID
           - REDDIT_CLIENT_SECRET: Your app client secret
           - REDDIT_USER_AGENT: "TrendMonitor/1.0 by u/yourusername"
    """
    try:
        # Lazy import to avoid requiring praw if not used
        try:
            import praw
        except ImportError:
            return (
                "❌ Error: praw library not installed\n"
                "   Install with: pip install praw\n"
                "   Documentation: https://praw.readthedocs.io/"
            )

        # Check for API credentials
        if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
            return (
                "❌ Error: Reddit API credentials not set\n"
                "   Required environment variables:\n"
                "   - REDDIT_CLIENT_ID\n"
                "   - REDDIT_CLIENT_SECRET\n"
                "   - REDDIT_USER_AGENT (optional)\n\n"
                "   Get credentials at: https://www.reddit.com/prefs/apps\n"
                "   Set with: export REDDIT_CLIENT_ID='your_client_id'\n"
                "            export REDDIT_CLIENT_SECRET='your_secret'"
            )

        # Default subreddits if none specified
        if subreddits is None:
            subreddits = ["all", "popular"]

        # Initialize Reddit API client
        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT
        )

        results = []
        results.append(f"# Reddit Trending Posts ({time_filter})\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        results.append(f"**Min Score**: {min_score}\n\n")

        for subreddit_name in subreddits:
            try:
                subreddit = reddit.subreddit(subreddit_name)
                results.append(f"\n## r/{subreddit_name}\n")

                # Fetch top posts
                posts = subreddit.top(time_filter=time_filter, limit=limit)

                post_count = 0
                for post in posts:
                    # Filter by minimum score
                    if post.score < min_score:
                        continue

                    post_count += 1

                    # Format post information
                    results.append(f"\n### {post_count}. {post.title}\n")
                    results.append(f"**Score**: {post.score:,} upvotes | **Comments**: {post.num_comments:,}\n")
                    results.append(f"**Author**: u/{post.author} | **Awards**: {post.total_awards_received}\n")
                    results.append(f"**URL**: https://reddit.com{post.permalink}\n")

                    # Include post selftext if available (limit length)
                    if post.selftext and len(post.selftext) > 0:
                        preview = post.selftext[:200] + "..." if len(post.selftext) > 200 else post.selftext
                        results.append(f"**Preview**: {preview}\n")

                    # Post metadata
                    results.append(f"**Created**: {datetime.fromtimestamp(post.created_utc).strftime('%Y-%m-%d %H:%M')}\n")
                    results.append(f"**Flair**: {post.link_flair_text or 'None'}\n")

                if post_count == 0:
                    results.append(f"*No posts above {min_score} score threshold*\n")

            except Exception as e:
                results.append(f"\n⚠️ Error fetching r/{subreddit_name}: {str(e)}\n")
                logger.error(f"Reddit API error for r/{subreddit_name}: {e}")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching Reddit trends: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_reddit_trending"]
