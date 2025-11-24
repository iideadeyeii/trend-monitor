"""
Web Scrape Tool (Async) - AutoGen 0.5.7

Perform web searches using Google Custom Search API.
Converted from synchronous WebScrapeSkill to async tool format.

SECURITY NOTE: Uses environment variables for API credentials instead of hardcoded keys.
"""

import aiohttp
import os
from typing import Annotated
import logging

logger = logging.getLogger(__name__)

# Get API credentials from environment (NEVER hardcode API keys!)
GOOGLE_CSE_API_KEY = os.getenv("GOOGLE_CSE_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")


async def google_custom_search(
    query: Annotated[str, "Search query string"],
    num_results: Annotated[int, "Number of results to return"] = 5
) -> str:
    """
    Perform web search using Google Custom Search Engine API

    Args:
        query: Search query string
        num_results: Number of results to return (default: 5, max: 10)

    Returns:
        Formatted search results with titles, links, and snippets

    Example:
        results = await google_custom_search("Python machine learning", num_results=5)

    Setup:
        Set environment variables:
        - GOOGLE_CSE_API_KEY: Your Google API key
        - GOOGLE_CSE_ID: Your Custom Search Engine ID
    """
    try:
        # Check for API credentials
        if not GOOGLE_CSE_API_KEY:
            return (
                "❌ Error: GOOGLE_CSE_API_KEY environment variable not set\n"
                "   Set it with: export GOOGLE_CSE_API_KEY='your_api_key'\n"
                "   Get an API key at: https://console.developers.google.com/"
            )

        if not GOOGLE_CSE_ID:
            return (
                "❌ Error: GOOGLE_CSE_ID environment variable not set\n"
                "   Set it with: export GOOGLE_CSE_ID='your_cse_id'\n"
                "   Create a CSE at: https://programmablesearchengine.google.com/"
            )

        # Limit results to API maximum
        num_results = min(num_results, 10)

        # Build request
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "q": query,
            "cx": GOOGLE_CSE_ID,
            "key": GOOGLE_CSE_API_KEY,
            "num": num_results
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get("items", [])

                    if not items:
                        return f"No results found for query: '{query}'"

                    # Get search metadata
                    search_info = data.get("searchInformation", {})
                    total_results = search_info.get("totalResults", "unknown")
                    search_time = search_info.get("searchTime", 0)

                    # Format output
                    output = (
                        f"🔍 Google Search Results for '{query}'\n"
                        f"   Total results: {total_results}\n"
                        f"   Search time: {search_time:.2f}s\n"
                        f"   Showing: {len(items)} results\n\n"
                    )

                    for i, item in enumerate(items, 1):
                        title = item.get("title", "No title")
                        link = item.get("link", "No link")
                        snippet = item.get("snippet", "No description")

                        # Truncate long snippets
                        if len(snippet) > 150:
                            snippet = snippet[:150] + "..."

                        output += (
                            f"{i}. **{title}**\n"
                            f"   URL: {link}\n"
                            f"   {snippet}\n\n"
                        )

                    logger.info(f"Google search: '{query}' returned {len(items)} results")
                    return output.strip()

                elif response.status == 403:
                    error_data = await response.json()
                    error_msg = error_data.get("error", {}).get("message", "Unknown error")
                    return (
                        f"❌ API Access Error (403)\n"
                        f"   Message: {error_msg}\n"
                        f"   Possible causes:\n"
                        f"   - Invalid API key\n"
                        f"   - API quota exceeded\n"
                        f"   - API not enabled for this project"
                    )

                elif response.status == 429:
                    return "⚠️ Rate limit exceeded. Please try again later."

                else:
                    error_text = await response.text()
                    logger.error(f"Google CSE API error {response.status}: {error_text}")
                    return f"❌ Error {response.status} from Google Custom Search API"

    except aiohttp.ClientError as e:
        logger.error(f"Network error during search: {e}")
        return f"❌ Network error: {str(e)}"
    except Exception as e:
        logger.error(f"Error performing search: {e}")
        return f"❌ Error: {str(e)}"


async def search_with_filters(
    query: Annotated[str, "Search query"],
    file_type: Annotated[str, "File type filter (e.g., 'pdf', 'doc', 'ppt')"] = None,
    site_search: Annotated[str, "Limit search to specific site (e.g., 'github.com')"] = None,
    date_restrict: Annotated[str, "Date restriction (e.g., 'd7' for last 7 days)"] = None,
    num_results: Annotated[int, "Number of results"] = 5
) -> str:
    """
    Perform advanced Google search with filters

    Args:
        query: Search query
        file_type: Filter by file type (pdf, doc, ppt, etc.)
        site_search: Limit to specific domain
        date_restrict: Date restriction (d[number]=days, w[number]=weeks, m[number]=months, y[number]=years)
        num_results: Number of results (default: 5)

    Returns:
        Formatted search results

    Example:
        # Search for PDF files on arXiv from last week
        results = await search_with_filters(
            "machine learning",
            file_type="pdf",
            site_search="arxiv.org",
            date_restrict="w1",
            num_results=5
        )
    """
    try:
        if not GOOGLE_CSE_API_KEY or not GOOGLE_CSE_ID:
            return "❌ Error: Google API credentials not configured"

        # Build params
        params = {
            "q": query,
            "cx": GOOGLE_CSE_ID,
            "key": GOOGLE_CSE_API_KEY,
            "num": min(num_results, 10)
        }

        # Add filters
        if file_type:
            params["fileType"] = file_type
        if site_search:
            params["siteSearch"] = site_search
            params["siteSearchFilter"] = "i"  # Include only from this site
        if date_restrict:
            params["dateRestrict"] = date_restrict

        url = "https://www.googleapis.com/customsearch/v1"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get("items", [])

                    if not items:
                        return f"No results found for query: '{query}' with applied filters"

                    # Format output with filter info
                    filters_applied = []
                    if file_type:
                        filters_applied.append(f"type:{file_type}")
                    if site_search:
                        filters_applied.append(f"site:{site_search}")
                    if date_restrict:
                        filters_applied.append(f"date:{date_restrict}")

                    output = (
                        f"🔍 Advanced Google Search\n"
                        f"   Query: '{query}'\n"
                        f"   Filters: {', '.join(filters_applied) if filters_applied else 'none'}\n"
                        f"   Results: {len(items)}\n\n"
                    )

                    for i, item in enumerate(items, 1):
                        title = item.get("title", "No title")
                        link = item.get("link", "No link")
                        snippet = item.get("snippet", "No description")

                        if len(snippet) > 150:
                            snippet = snippet[:150] + "..."

                        output += f"{i}. **{title}**\n   {link}\n   {snippet}\n\n"

                    logger.info(f"Advanced search with filters returned {len(items)} results")
                    return output.strip()

                else:
                    return f"❌ Error {response.status} from Google API"

    except Exception as e:
        logger.error(f"Error in advanced search: {e}")
        return f"❌ Error: {str(e)}"
