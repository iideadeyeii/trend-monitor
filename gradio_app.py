#!/usr/bin/env python3
"""
Trend Monitor - Gradio Web Interface

A user-friendly web interface for generating AI-focused trend reports
from multiple platforms (Hacker News, X/Twitter, GitHub, Dev.to, Lobste.rs, RSS).
"""

import gradio as gr
import asyncio
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add tools directory to path
sys.path.insert(0, str(Path(__file__).parent / "tools"))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / "config" / ".env")

# Import platform tools
from hackernews_trending import fetch_hackernews_trending
from x_trends_via_grok import fetch_x_trends_via_grok
from lobsters_trending import fetch_lobsters_trending
from devto_trending import fetch_devto_trending
from github_trending import fetch_github_trending
from rss_feed_monitor import fetch_rss_feeds


async def generate_trend_report(
    focus_topic: str,
    include_x: bool = True,
    include_hn: bool = True,
    include_github: bool = True,
    include_devto: bool = True,
    include_lobsters: bool = True,
    include_rss: bool = True,
    progress=gr.Progress()
) -> tuple[str, str]:
    """
    Generate a comprehensive trend report focused on the specified topic.

    Args:
        focus_topic: Main topic to focus on (e.g., "AI", "machine learning")
        include_*: Boolean flags for each platform
        progress: Gradio progress tracker

    Returns:
        Tuple of (report_content, output_filename)
    """

    if not focus_topic.strip():
        return "❌ Error: Please enter a focus topic", ""

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_topic = focus_topic.lower().replace(" ", "_").replace("/", "_")[:30]
    output_file = f'output/{safe_topic}_trends_{timestamp}.md'

    results = []
    total_platforms = sum([include_x, include_hn, include_github, include_devto, include_lobsters, include_rss])
    current_platform = 0

    # Header
    results.append(f'# {focus_topic.title()} - Technology Trends Report')
    results.append(f'**Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    results.append(f'**Focus**: {focus_topic}')

    platforms_enabled = []
    if include_x: platforms_enabled.append("X/Twitter")
    if include_hn: platforms_enabled.append("Hacker News")
    if include_github: platforms_enabled.append("GitHub")
    if include_devto: platforms_enabled.append("Dev.to")
    if include_lobsters: platforms_enabled.append("Lobste.rs")
    if include_rss: platforms_enabled.append("RSS Feeds")

    results.append(f'**Sources**: {", ".join(platforms_enabled)}\n')
    results.append('---\n')

    # X via Grok
    if include_x:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching X/Twitter trends ({current_platform}/{total_platforms})...")

        try:
            x_result = await fetch_x_trends_via_grok(
                topic=focus_topic,
                time_period='today',
                result_count=10,
                include_metrics=True
            )
            results.append('## X (Twitter) - Real-Time Trends\n')
            results.append(x_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## X (Twitter) - Error\n\n❌ {str(e)}\n\n---\n')

    # Hacker News
    if include_hn:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching Hacker News stories ({current_platform}/{total_platforms})...")

        try:
            hn_result = await fetch_hackernews_trending(
                story_type='top',
                limit=20,
                min_score=50
            )
            results.append('## Hacker News - Top Stories\n')
            results.append(hn_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## Hacker News - Error\n\n❌ {str(e)}\n\n---\n')

    # GitHub Trending
    if include_github:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching GitHub repositories ({current_platform}/{total_platforms})...")

        try:
            github_result = await fetch_github_trending(
                language='python',
                since='weekly',
                limit=10,
                min_stars=50
            )
            results.append('## GitHub Trending - Python Repositories\n')
            results.append(github_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## GitHub Trending - Error\n\n❌ {str(e)}\n\n---\n')

    # Dev.to
    if include_devto:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching Dev.to articles ({current_platform}/{total_platforms})...")

        # Try topic as tag first, otherwise fetch recent
        topic_as_tag = focus_topic.lower().replace(" ", "")
        try:
            devto_result = await fetch_devto_trending(
                tag=topic_as_tag if len(topic_as_tag) < 20 else None,
                limit=10,
                min_reactions=5
            )
            results.append(f'## Dev.to - {focus_topic.title()} Articles\n')
            results.append(devto_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## Dev.to - Error\n\n❌ {str(e)}\n\n---\n')

    # Lobste.rs
    if include_lobsters:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching Lobste.rs stories ({current_platform}/{total_platforms})...")

        # Try topic as tag
        topic_as_tag = focus_topic.lower().replace(" ", "")
        try:
            lobsters_result = await fetch_lobsters_trending(
                filter_tag=topic_as_tag if len(topic_as_tag) < 20 else None,
                hours_back=168,  # 1 week
                min_score=3
            )
            results.append(f'## Lobste.rs - {focus_topic.title()} Stories\n')
            results.append(lobsters_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## Lobste.rs - Error\n\n❌ {str(e)}\n\n---\n')

    # RSS Feeds
    if include_rss:
        current_platform += 1
        progress((current_platform / total_platforms), desc=f"Fetching RSS feeds ({current_platform}/{total_platforms})...")

        # Generate keywords from focus topic
        keywords = [focus_topic]
        if " " in focus_topic:
            keywords.extend(focus_topic.split())

        try:
            rss_result = await fetch_rss_feeds(
                feed_urls=[
                    'https://feeds.arstechnica.com/arstechnica/technology-lab',
                    'https://www.theverge.com/rss/index.xml',
                    'https://techcrunch.com/feed/'
                ],
                hours_back=48,
                limit_per_feed=5,
                keywords=keywords
            )
            results.append(f'## RSS Feeds - {focus_topic.title()} News (Last 48 Hours)\n')
            results.append(rss_result)
            results.append('\n---\n')
        except Exception as e:
            results.append(f'## RSS Feeds - Error\n\n❌ {str(e)}\n\n---\n')

    # Footer
    results.append('\n## Summary\n')
    results.append(f'- **Focus Topic**: {focus_topic}')
    results.append(f'- **Total Sources**: {len(platforms_enabled)} platforms')
    results.append(f'- **Time Range**: Last 24-168 hours (platform dependent)')
    results.append(f'- **Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    results.append(f'\n**Report saved to**: {output_file}')

    # Write to file
    Path('output').mkdir(exist_ok=True)
    output_content = '\n'.join(results)

    with open(output_file, 'w') as f:
        f.write(output_content)

    progress(1.0, desc="✅ Report complete!")

    return output_content, str(Path(output_file).absolute())


def generate_report_wrapper(focus_topic, include_x, include_hn, include_github, include_devto, include_lobsters, include_rss):
    """Wrapper to run async function in Gradio."""
    return asyncio.run(generate_trend_report(
        focus_topic,
        include_x,
        include_hn,
        include_github,
        include_devto,
        include_lobsters,
        include_rss
    ))


# Create Gradio interface
with gr.Blocks(title="Trend Monitor") as app:
    gr.Markdown("""
    # 📊 Trend Monitor

    Generate comprehensive trend reports from multiple tech platforms.

    **Platforms**: X/Twitter (via Grok), Hacker News, GitHub, Dev.to, Lobste.rs, RSS Feeds
    """)

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### Configuration")

            focus_topic = gr.Textbox(
                label="Focus Topic",
                placeholder="e.g., AI, machine learning, cybersecurity, web development",
                value="artificial intelligence",
                info="Main topic to focus the trend search on"
            )

            gr.Markdown("### Select Platforms")

            include_x = gr.Checkbox(label="X/Twitter (via Grok)", value=True, info="Real-time social trends (~2s)")
            include_hn = gr.Checkbox(label="Hacker News", value=True, info="Tech community discussions")
            include_github = gr.Checkbox(label="GitHub Trending", value=True, info="Popular repositories")
            include_devto = gr.Checkbox(label="Dev.to", value=True, info="Developer articles")
            include_lobsters = gr.Checkbox(label="Lobste.rs", value=True, info="Computing-focused community")
            include_rss = gr.Checkbox(label="RSS Feeds", value=True, info="Tech news aggregation")

            generate_btn = gr.Button("🔍 Generate Trend Report", variant="primary", size="lg")

            gr.Markdown("""
            ---
            **Tips**:
            - Broad topics: "AI", "cybersecurity", "cloud computing"
            - Specific topics: "LLM fine-tuning", "Rust async", "React hooks"
            - Processing time: ~5-15 seconds depending on platforms selected
            """)

        with gr.Column(scale=2):
            gr.Markdown("### Generated Report")

            report_output = gr.Textbox(
                label="Trend Report",
                lines=30,
                max_lines=50,
                placeholder="Generated trend report will appear here...",
                interactive=False
            )

            file_output = gr.Textbox(
                label="Report File Path",
                placeholder="File path will appear here after generation...",
                interactive=False
            )

            gr.Markdown("""
            **Report Contents**:
            - Real-time X/Twitter trends with engagement metrics
            - Top Hacker News stories with scores and comments
            - Trending GitHub repositories with stars and descriptions
            - Dev.to articles with reactions
            - Lobste.rs computing discussions
            - Latest RSS news articles

            Reports are saved to `output/` directory and can be accessed via Samba share.
            """)

    # Connect button to generation function
    generate_btn.click(
        fn=generate_report_wrapper,
        inputs=[focus_topic, include_x, include_hn, include_github, include_devto, include_lobsters, include_rss],
        outputs=[report_output, file_output]
    )

    # Examples
    gr.Examples(
        examples=[
            ["artificial intelligence", True, True, True, True, True, True],
            ["machine learning", True, True, True, True, False, True],
            ["cybersecurity", True, True, True, True, True, True],
            ["web development", False, True, True, True, False, True],
            ["rust programming", False, True, True, True, True, False],
        ],
        inputs=[focus_topic, include_x, include_hn, include_github, include_devto, include_lobsters, include_rss],
        label="Example Topics"
    )


if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7880,
        share=False,
        show_error=True
    )
