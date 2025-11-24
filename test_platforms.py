#!/usr/bin/env python3
"""
Test script for Trend Monitor platforms
Tests each platform individually to verify functionality
"""
import asyncio
import sys
import os
from pathlib import Path

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent / "tools"))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / "config" / ".env")

async def test_hackernews():
    """Test Hacker News integration"""
    print("\n" + "="*60)
    print("Testing Hacker News...")
    print("="*60)
    try:
        from hackernews_trending import fetch_hackernews_trending
        result = await fetch_hackernews_trending(story_type="top", limit=5, min_score=50)
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def test_lobsters():
    """Test Lobste.rs integration"""
    print("\n" + "="*60)
    print("Testing Lobste.rs...")
    print("="*60)
    try:
        from lobsters_trending import fetch_lobsters_trending
        result = await fetch_lobsters_trending(hours_back=24, min_score=5)
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def test_devto():
    """Test Dev.to integration"""
    print("\n" + "="*60)
    print("Testing Dev.to...")
    print("="*60)
    try:
        from devto_trending import fetch_devto_trending
        result = await fetch_devto_trending(top_period="week", limit=5, min_reactions=10)
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def test_github():
    """Test GitHub Trending integration"""
    print("\n" + "="*60)
    print("Testing GitHub Trending...")
    print("="*60)
    try:
        from github_trending import fetch_github_trending
        result = await fetch_github_trending(language="python", since="daily", limit=5, min_stars=10)
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def test_x_via_grok():
    """Test X (Twitter) via Grok integration"""
    print("\n" + "="*60)
    print("Testing X via Grok...")
    print("="*60)

    # Check for API key
    xai_key = os.getenv("XAI_API_KEY")
    if not xai_key or xai_key == "xai-your-api-key-here":
        print("⚠️  Skipping - XAI_API_KEY not configured")
        return "⚠️"

    try:
        from x_trends_via_grok import fetch_x_trends_via_grok
        result = await fetch_x_trends_via_grok(topic="AI", time_period="today", result_count=5)
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def test_rss():
    """Test RSS feed integration"""
    print("\n" + "="*60)
    print("Testing RSS Feeds...")
    print("="*60)
    try:
        from rss_feed_monitor import fetch_rss_feeds
        result = await fetch_rss_feeds(
            feed_urls=["https://feeds.arstechnica.com/arstechnica/technology-lab"],
            hours_back=24,
            limit_per_feed=5
        )
        print(result)
        return "✅" if "❌" not in result else "❌"
    except Exception as e:
        print(f"❌ Error: {e}")
        return "❌"

async def main():
    """Run all platform tests"""
    print("\n" + "="*60)
    print("TREND MONITOR - Platform Testing")
    print("="*60)

    results = {}

    # Test each platform
    results["Hacker News"] = await test_hackernews()
    results["Lobste.rs"] = await test_lobsters()
    results["Dev.to"] = await test_devto()
    results["GitHub Trending"] = await test_github()
    results["X via Grok"] = await test_x_via_grok()
    results["RSS Feeds"] = await test_rss()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for platform, status in results.items():
        print(f"{status} {platform}")

    # Count results
    passed = sum(1 for s in results.values() if s == "✅")
    failed = sum(1 for s in results.values() if s == "❌")
    skipped = sum(1 for s in results.values() if s == "⚠️")

    print(f"\nPassed: {passed}/{len(results)}")
    if skipped:
        print(f"Skipped: {skipped} (API key not configured)")
    if failed:
        print(f"Failed: {failed}")

    print("\n" + "="*60)

if __name__ == "__main__":
    asyncio.run(main())
