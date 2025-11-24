"""
Keyword Filter Tool - AutoGen 0.5.7

Advanced keyword filtering with support for:
- Basic keywords
- Mandatory keywords (+keyword)
- Exclusion keywords (!keyword)
- Regex patterns
- Score weighting
"""

import re
from typing import Annotated, List, Dict
import logging

logger = logging.getLogger(__name__)


async def filter_by_keywords(
    content: Annotated[str, "Content to filter (can be multi-line text)"],
    keywords: Annotated[List[str], "List of keywords with optional +/! prefixes"],
    case_sensitive: Annotated[bool, "Case-sensitive matching"] = False
) -> str:
    """
    Filter content using advanced keyword rules

    Args:
        content: Text content to filter (e.g., trend results)
        keywords: List of keywords with optional prefixes:
                  - Regular: 'AI' (match if present)
                  - Mandatory: '+machine learning' (must be present)
                  - Exclusion: '!crypto' (must NOT be present)
        case_sensitive: Whether to use case-sensitive matching

    Returns:
        Filtered content or rejection message

    Example:
        filtered = await filter_by_keywords(
            content=trend_results,
            keywords=["+AI", "+machine learning", "!crypto", "GPT"],
            case_sensitive=False
        )

    Keyword Syntax:
        - No prefix: Optional keyword (adds score if present)
        - '+' prefix: Mandatory (must be present)
        - '!' prefix: Exclusion (must NOT be present)
    """
    try:
        # Parse keywords into categories
        mandatory = []
        excluded = []
        optional = []

        for keyword in keywords:
            keyword = keyword.strip()
            if keyword.startswith('+'):
                mandatory.append(keyword[1:].strip())
            elif keyword.startswith('!'):
                excluded.append(keyword[1:].strip())
            else:
                optional.append(keyword)

        # Prepare content for matching
        text = content if case_sensitive else content.lower()

        # Check mandatory keywords
        for keyword in mandatory:
            search_term = keyword if case_sensitive else keyword.lower()
            if search_term not in text:
                return f"❌ Content rejected: Missing mandatory keyword '{keyword}'"

        # Check exclusion keywords
        for keyword in excluded:
            search_term = keyword if case_sensitive else keyword.lower()
            if search_term in text:
                return f"❌ Content rejected: Contains excluded keyword '{keyword}'"

        # Calculate relevance score based on optional keywords
        matches = []
        for keyword in optional:
            search_term = keyword if case_sensitive else keyword.lower()
            count = text.count(search_term)
            if count > 0:
                matches.append(f"'{keyword}' ({count}x)")

        # Generate result
        result = []
        result.append("✅ Content passed keyword filter\n\n")

        if mandatory:
            result.append(f"**Mandatory keywords met**: {', '.join(f\"'{k}\" for k in mandatory)}\n")

        if excluded:
            result.append(f"**Excluded keywords avoided**: {', '.join(f\"'{k}\" for k in excluded)}\n")

        if matches:
            result.append(f"**Optional keywords found**: {', '.join(matches)}\n")
            result.append(f"**Relevance score**: {len(matches)}/{len(optional)} optional keywords\n")
        elif optional:
            result.append(f"**Note**: 0/{len(optional)} optional keywords matched\n")

        result.append("\n" + "-" * 50 + "\n\n")
        result.append(content)

        return "".join(result)

    except Exception as e:
        error_msg = f"❌ Error filtering keywords: {str(e)}"
        logger.error(error_msg)
        return error_msg


async def extract_keywords(
    content: Annotated[str, "Content to analyze"],
    top_n: Annotated[int, "Number of top keywords to extract"] = 10
) -> str:
    """
    Extract most common keywords/phrases from content

    Args:
        content: Text content to analyze
        top_n: Number of top keywords to return

    Returns:
        List of most common keywords with frequency counts

    Example:
        keywords = await extract_keywords(content=trend_results, top_n=15)
    """
    try:
        # Simple word frequency analysis
        # Remove common stop words
        stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                          'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
                          'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                          'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these',
                          'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'my', 'your',
                          'his', 'her', 'its', 'our', 'their'])

        # Extract words (alphanumeric + hyphen)
        words = re.findall(r'\b[a-zA-Z0-9\-]{3,}\b', content.lower())

        # Count frequencies
        word_freq = {}
        for word in words:
            if word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1

        # Sort by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)

        # Format results
        results = []
        results.append(f"# Top {top_n} Keywords\n\n")
        results.append("| Rank | Keyword | Frequency |\n")
        results.append("|------|---------|----------|\n")

        for idx, (word, count) in enumerate(sorted_words[:top_n], 1):
            results.append(f"| {idx} | {word} | {count} |\n")

        return "".join(results)

    except Exception as e:
        error_msg = f"❌ Error extracting keywords: {str(e)}"
        logger.error(error_msg)
        return error_msg


# Tool metadata for AutoGen registration
__all__ = ["filter_by_keywords", "extract_keywords"]
