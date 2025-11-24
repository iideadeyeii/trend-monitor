# Trend Monitor - Setup Guide

**Step-by-step instructions to get your trend monitoring system running**

---

## Prerequisites

✅ **Already Available on big-box:**
- AutoGen 0.5.7 (agentic conda environment)
- LM-Studio (localhost:1234) with Gemma-3-27B
- Python 3.11
- Home Assistant (192.168.1.34:8123)
- Audio API (localhost:5006)

⚠️ **Needs Installation:**
- Python libraries: praw, feedparser
- Reddit API credentials

---

## Step 1: Install Dependencies

```bash
cd ~/Projects/trend-monitor

# Activate agentic conda environment
conda activate agentic

# Install platform libraries
pip install praw feedparser aiohttp pyyaml

# Verify installations
python -c "import praw; print('✓ praw')"
python -c "import feedparser; print('✓ feedparser')"
python -c "import aiohttp; print('✓ aiohttp')"
```

**Expected output:**
```
✓ praw
✓ feedparser
✓ aiohttp
```

---

## Step 2: Get Reddit API Credentials

### 2.1 Create Reddit App

1. **Go to Reddit Apps page:**
   - https://www.reddit.com/prefs/apps
   - Log in to your Reddit account

2. **Click "Create App" or "Create Another App"**

3. **Fill in the form:**
   - **Name**: TrendMonitor
   - **App type**: Select "script"
   - **Description**: Personal trend monitoring tool
   - **About URL**: (leave blank)
   - **Redirect URI**: http://localhost:8080 (required but not used)
   - **Permissions**: (leave default)

4. **Click "Create app"**

### 2.2 Copy Credentials

After creating the app, you'll see:
```
[App Icon] TrendMonitor
personal use script
CLIENT_ID_HERE          ← Copy this (under app name)
secret: CLIENT_SECRET_HERE    ← Copy this
```

**Your credentials:**
- **Client ID**: The string directly under your app name (14 characters)
- **Client Secret**: The string after "secret:" (~27 characters)

---

## Step 3: Configure Environment

### 3.1 Create .env File

```bash
cd ~/Projects/trend-monitor/config

# Copy template
cp .env.template .env

# Edit with your credentials
nano .env
```

### 3.2 Fill in Credentials

```bash
# Reddit API (REQUIRED)
REDDIT_CLIENT_ID=abc123xyz789      # Your 14-char client ID
REDDIT_CLIENT_SECRET=AbCd123...    # Your ~27-char secret
REDDIT_USER_AGENT=TrendMonitor/1.0 by u/yourusername  # Replace with your username

# LM-Studio (Already configured)
LMSTUDIO_BASE_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=gemma-3-27b

# Home Assistant (Optional)
HA_URL=http://192.168.1.34:8123
HA_TOKEN=your_token_here  # Get from HA Profile → Long-Lived Access Tokens

# Other platforms (Optional - skip for now)
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
SMTP_SERVER=
SMTP_PORT=
SMTP_USERNAME=
SMTP_PASSWORD=
```

**Save and exit:** Ctrl+O, Enter, Ctrl+X

### 3.3 Load Environment Variables

```bash
# Load variables for current session
set -a
source ~/Projects/trend-monitor/config/.env
set +a

# Verify
echo $REDDIT_CLIENT_ID
echo $REDDIT_CLIENT_SECRET
```

---

## Step 4: Configure Preferences

### 4.1 Create config.yaml

```bash
cd ~/Projects/trend-monitor/config

# Copy template
cp config.template.yaml config.yaml

# Edit preferences
nano config.yaml
```

### 4.2 Customize Settings

**Key sections to customize:**

```yaml
# Subreddits to monitor
reddit:
  subreddits:
    - "technology"     # General tech news
    - "programming"    # Programming discussions
    - "MachineLearning" # AI/ML topics
    - "homelab"        # Home lab setups
    - "selfhosted"     # Self-hosting
    # Add your favorites!

# Keywords to filter
keywords:
  mandatory:
    - "+AI"            # Must contain "AI"
    - "+machine learning"  # Must contain this phrase
  excluded:
    - "!cryptocurrency"  # Exclude crypto content
    - "!NFT"            # Exclude NFT content
  optional:
    - "GPU"             # Nice to have
    - "neural network"
    - "LLM"
    - "AutoGen"
```

**Tip:** Start with permissive settings, then tighten based on results.

---

## Step 5: Test Individual Tools

### 5.1 Test Reddit Integration

```bash
cd ~/Projects/trend-monitor

# Test Reddit tool
python -c "
import asyncio
from tools.reddit_trending import fetch_reddit_trending

async def test():
    result = await fetch_reddit_trending(
        subreddits=['technology'],
        time_filter='day',
        limit=3,
        min_score=50
    )
    print(result)

asyncio.run(test())
"
```

**Expected output:**
```
# Reddit Trending Posts (day)
**Fetched**: 2025-11-24 14:30:00
**Min Score**: 50

## r/technology

### 1. [Post Title Here]
**Score**: 1,234 upvotes | **Comments**: 567
...
```

### 5.2 Test Hacker News Integration

```bash
# Test HN tool (no credentials needed!)
python -c "
import asyncio
from tools.hackernews_trending import fetch_hackernews_trending

async def test():
    result = await fetch_hackernews_trending(
        story_type='top',
        limit=3,
        min_score=50
    )
    print(result)

asyncio.run(test())
"
```

### 5.3 Test RSS Feeds

```bash
# Test RSS tool
python -c "
import asyncio
from tools.rss_feed_monitor import fetch_rss_feeds

async def test():
    result = await fetch_rss_feeds(
        feed_urls=['https://techcrunch.com/feed/'],
        hours_back=24,
        limit_per_feed=3
    )
    print(result)

asyncio.run(test())
"
```

---

## Step 6: Create Main Script

Create `main.py` in the project root:

```python
#!/usr/bin/env python3
"""
Trend Monitor - Main Script
Aggregates trends from multiple platforms and generates reports
"""

import asyncio
import argparse
from datetime import datetime
from pathlib import Path

# Import tools
from tools.reddit_trending import fetch_reddit_trending
from tools.hackernews_trending import fetch_hackernews_trending
from tools.rss_feed_monitor import fetch_rss_feeds
from tools.keyword_filter import filter_by_keywords

async def main():
    parser = argparse.ArgumentParser(description='Trend Monitor')
    parser.add_argument('--platforms', nargs='+', default=['reddit', 'hackernews'],
                      help='Platforms to monitor (reddit, hackernews, rss)')
    parser.add_argument('--output', default=None,
                      help='Output file path')
    args = parser.parse_args()

    results = []
    results.append(f"# Trend Monitor Report\\n")
    results.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n\\n")

    # Fetch from platforms
    if 'reddit' in args.platforms:
        print("📡 Fetching Reddit trends...")
        reddit_results = await fetch_reddit_trending(
            subreddits=['technology', 'programming'],
            time_filter='day',
            limit=5,
            min_score=100
        )
        results.append(reddit_results)
        results.append("\\n---\\n\\n")

    if 'hackernews' in args.platforms:
        print("📡 Fetching Hacker News trends...")
        hn_results = await fetch_hackernews_trending(
            story_type='top',
            limit=10,
            min_score=50
        )
        results.append(hn_results)
        results.append("\\n---\\n\\n")

    # Output
    output_text = "".join(results)

    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(output_text)
        print(f"✅ Report saved to: {args.output}")
    else:
        print(output_text)

if __name__ == "__main__":
    asyncio.run(main())
```

**Make executable:**
```bash
chmod +x ~/Projects/trend-monitor/main.py
```

---

## Step 7: Run First Test

```bash
cd ~/Projects/trend-monitor

# Activate environment
conda activate agentic

# Load environment variables
set -a; source config/.env; set +a

# Run test
python main.py --output ./output/test_$(date +%Y%m%d_%H%M%S).md
```

**Expected output:**
```
📡 Fetching Reddit trends...
📡 Fetching Hacker News trends...
✅ Report saved to: ./output/test_20251124_143045.md
```

**View results:**
```bash
cat ./output/test_*.md | less
```

---

## Step 8: Set Up Automation (Optional)

### Option A: Cron Job

```bash
# Edit crontab
crontab -e

# Add entry (runs at 8am, 12pm, 6pm daily)
0 8,12,18 * * * cd ~/Projects/trend-monitor && set -a && source config/.env && set +a && conda run -n agentic python main.py --output ./output/trends_\$(date +\%Y\%m\%d_\%H\%M\%S).md >> logs/cron.log 2>&1
```

### Option B: systemd Timer (More reliable)

**Create service file:**
```bash
sudo nano /etc/systemd/system/trend-monitor.service
```

```ini
[Unit]
Description=Trend Monitor Service
After=network.target

[Service]
Type=oneshot
User=deadeye
WorkingDirectory=/home/deadeye/Projects/trend-monitor
EnvironmentFile=/home/deadeye/Projects/trend-monitor/config/.env
ExecStart=/home/deadeye/miniconda3/envs/agentic/bin/python main.py --output ./output/trends_%Y%m%d_%H%M%S.md
StandardOutput=append:/home/deadeye/Projects/trend-monitor/logs/service.log
StandardError=append:/home/deadeye/Projects/trend-monitor/logs/service.log

[Install]
WantedBy=multi-user.target
```

**Create timer file:**
```bash
sudo nano /etc/systemd/system/trend-monitor.timer
```

```ini
[Unit]
Description=Trend Monitor Timer
Requires=trend-monitor.service

[Timer]
OnCalendar=*-*-* 08,12,18:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now trend-monitor.timer

# Check status
systemctl status trend-monitor.timer
systemctl list-timers trend-monitor.timer
```

---

## Verification Checklist

- [ ] Reddit API credentials configured
- [ ] Environment variables loaded
- [ ] Dependencies installed (praw, feedparser)
- [ ] Individual tools tested successfully
- [ ] main.py created and executable
- [ ] First test run successful
- [ ] Output directory has report file
- [ ] (Optional) Automation configured

---

## Troubleshooting

### "REDDIT_CLIENT_ID not set"

```bash
# Check environment variables
echo $REDDIT_CLIENT_ID

# If empty, reload .env
set -a; source ~/Projects/trend-monitor/config/.env; set +a
```

### "ModuleNotFoundError: No module named 'praw'"

```bash
# Verify conda environment
conda activate agentic
which python  # Should show ~/miniconda3/envs/agentic/bin/python

# Reinstall
pip install praw feedparser
```

### "401 Unauthorized" from Reddit

- Verify Client ID and Secret are correct
- Check User-Agent includes your Reddit username
- Try creating a new Reddit app

### No Results Returned

- Lower `min_score` threshold (try 10-50)
- Check internet connection
- Verify subreddit names are correct (case-sensitive)

---

## Next Steps

1. **Customize keywords** - Edit `config/config.yaml` to match your interests
2. **Add more platforms** - Enable RSS feeds, add custom subreddits
3. **Integrate notifications** - Set up Home Assistant, Telegram, or Email alerts
4. **Schedule automation** - Set up cron or systemd timer
5. **Connect to AI agents** - Integrate with your agentic system for analysis

---

**🎉 Setup Complete!**

Your trend monitoring system is ready. Run `python main.py` anytime to get the latest trends!

**Useful Commands:**
```bash
# Manual run
cd ~/Projects/trend-monitor && conda activate agentic && python main.py

# With custom platforms
python main.py --platforms reddit hackernews rss

# Save to specific file
python main.py --output ~/Desktop/trends.md

# View recent reports
ls -lht output/ | head -10
cat output/trends_latest.md
```
