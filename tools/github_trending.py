"""
GitHub Trending Tool - AutoGen 0.5.7

Fetch trending repositories from GitHub.
Uses GitHub's official Search API - no authentication required for basic use.

Note: GitHub's API has rate limits (60 requests/hour without auth, 5000 with auth).
For production use, consider adding a GitHub Personal Access Token.
"""

import asyncio
from typing import Annotated, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# GitHub official API
GITHUB_API_BASE = "https://api.github.com"


async def fetch_github_trending(
    language: Annotated[str, "Programming language filter (e.g., 'python', 'javascript')"] = None,
    since: Annotated[str, "Time period: daily, weekly, monthly"] = "daily",
    limit: Annotated[int, "Number of repositories to fetch"] = 10,
    min_stars: Annotated[int, "Minimum total stars"] = 100
) -> str:
    """
    Fetch trending repositories from GitHub

    Args:
        language: Programming language to filter by (python, javascript, go, etc.)
        since: Time period for trending (daily/weekly/monthly)
        limit: Number of repositories to return
        min_stars: Minimum total stars for the repository

    Returns:
        Formatted string with trending repositories

    Example:
        trends = await fetch_github_trending(
            language="python",
            since="daily",
            limit=10,
            min_stars=100
        )

    Note:
        - Uses GitHub's official Search API
        - No authentication required (60 req/hour limit)
        - Languages: python, javascript, go, rust, typescript, java, etc.
        - Since: daily (last day), weekly (last week), monthly (last month)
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

        # Calculate date range based on 'since' parameter
        time_ranges = {
            "daily": 1,
            "weekly": 7,
            "monthly": 30
        }
        days_back = time_ranges.get(since, 1)
        date_threshold = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')

        # Build search query
        query_parts = [f"created:>{date_threshold}"]
        if language:
            query_parts.append(f"language:{language}")
        if min_stars:
            query_parts.append(f"stars:>={min_stars}")

        query = " ".join(query_parts)

        # Fetch from GitHub Search API
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "TrendMonitor/1.0"
        }
        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": limit
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{GITHUB_API_BASE}/search/repositories",
                params=params,
                headers=headers
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    return f"❌ Error: Failed to fetch GitHub repos (HTTP {response.status})\n{error_text[:200]}"

                data = await response.json()

        repos = data.get('items', [])

        if not repos:
            lang_msg = f" ({language})" if language else ""
            return f"❌ No trending repositories found on GitHub{lang_msg} in the last {since}"

        # Format results
        results = []
        results.append(f"# GitHub Trending Repositories\n")
        results.append(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if language:
            results.append(f"**Language**: {language.title()}\n")
        results.append(f"**Period**: {since.title()} (created after {date_threshold})\n")
        results.append(f"**Min Stars**: {min_stars}\n")
        results.append(f"**Repositories Found**: {len(repos)}\n\n")

        for idx, repo in enumerate(repos, 1):
            results.append(f"\n## {idx}. {repo['name']}\n")
            results.append(f"**Author**: {repo['owner']['login']}\n")

            # Stars and forks
            results.append(f"**Stars**: {repo['stargazers_count']:,}\n")
            results.append(f"**Forks**: {repo['forks_count']:,}\n")

            # Language
            if repo.get('language'):
                results.append(f"**Language**: {repo['language']}\n")

            # Open issues
            if repo.get('open_issues_count'):
                results.append(f"**Open Issues**: {repo['open_issues_count']}\n")

            # URL
            results.append(f"**URL**: {repo['html_url']}\n")

            # Description
            if repo.get('description'):
                preview = repo['description'][:200] + "..." if len(repo['description']) > 200 else repo['description']
                results.append(f"**Description**: {preview}\n")

            # Created date
            created = repo['created_at'].split('T')[0]
            results.append(f"**Created**: {created}\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error fetching GitHub trending: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["fetch_github_trending"]
