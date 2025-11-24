# Trend Monitor - Gradio Web UI Guide

**Created**: 2025-11-24
**Port**: 7880
**Status**: ✅ PRODUCTION READY

---

## Overview

The Trend Monitor Gradio Web UI provides a user-friendly browser-based interface for generating comprehensive trend reports from multiple tech platforms.

**Access**:
- **Local**: http://localhost:7880
- **Network**: http://192.168.1.232:7880

---

## Quick Start

### 1. Start the Web UI

```bash
cd ~/Projects/trend-monitor
conda activate agentic
./start_webui.sh
```

Or manually:
```bash
cd ~/Projects/trend-monitor
source ~/miniconda3/bin/activate
conda activate agentic
python gradio_app.py
```

### 2. Access in Browser

Open your browser and navigate to:
- http://localhost:7880 (local)
- http://192.168.1.232:7880 (network)

### 3. Generate a Report

1. **Enter Focus Topic**: e.g., "artificial intelligence", "cybersecurity", "rust programming"
2. **Select Platforms**: Check/uncheck platforms to include
3. **Click "Generate Trend Report"**: Wait 5-15 seconds for processing
4. **View Results**: Report appears in the text box
5. **File Path**: Full path to saved markdown file appears below

---

## Features

### Input Configuration

**Focus Topic** (Required):
- Main subject for trend search
- Examples: "AI", "machine learning", "web development", "cybersecurity"
- Can be broad or specific
- Used for keyword filtering and platform tag matching

**Platform Selection**:
- ✅ **X/Twitter (via Grok)**: Real-time social trends (~2-3 seconds)
- ✅ **Hacker News**: Top tech community stories
- ✅ **GitHub Trending**: Popular Python repositories
- ✅ **Dev.to**: Developer articles and tutorials
- ✅ **Lobste.rs**: Computing-focused discussions
- ✅ **RSS Feeds**: Latest tech news (Ars Technica, The Verge, TechCrunch)

### Output

**Report Contents**:
1. **Header**: Topic, timestamp, sources
2. **X/Twitter Trends**: Real-time posts with engagement metrics (likes, retweets, views)
3. **Hacker News**: Top stories with scores and comment counts
4. **GitHub**: Trending repositories with stars, forks, descriptions
5. **Dev.to**: Articles with reaction counts and reading time
6. **Lobste.rs**: Community discussions with scores
7. **RSS Feeds**: Latest news articles with summaries
8. **Summary**: Report metadata

**Report Format**: Structured markdown
**File Location**: `output/<topic>_trends_<timestamp>.md`
**File Size**: Typically 15-30KB (300-600 lines)

---

## Usage Examples

### Example 1: AI Research

**Configuration**:
- Focus Topic: `artificial intelligence`
- Platforms: All enabled

**Expected Output**:
- X/Twitter: 10 trending AI posts with engagement
- Hacker News: 20 top stories (AI-related will stand out)
- GitHub: 10 Python AI/ML repositories from past week
- Dev.to: Articles tagged with "ai"
- Lobste.rs: Stories tagged with "ai"
- RSS: AI-related news from last 48 hours

**Processing Time**: ~10-15 seconds
**Report Size**: ~25KB

### Example 2: Web Development (Faster)

**Configuration**:
- Focus Topic: `web development`
- Platforms: Hacker News, GitHub, Dev.to, RSS (X disabled)

**Expected Output**:
- Hacker News: Top 20 stories
- GitHub: Python web frameworks
- Dev.to: Web development articles
- RSS: Web tech news

**Processing Time**: ~5-8 seconds (no X via Grok)
**Report Size**: ~18KB

### Example 3: Niche Topic

**Configuration**:
- Focus Topic: `rust async programming`
- Platforms: GitHub, Lobste.rs, Hacker News

**Expected Output**:
- GitHub: Rust async libraries and tools
- Lobste.rs: Rust-related discussions
- Hacker News: Rust mentions in top stories

**Processing Time**: ~6-10 seconds
**Report Size**: ~12KB

---

## Performance

### Processing Times

| Platforms Selected | Typical Time | Notes |
|-------------------|--------------|-------|
| All 6 platforms | 10-15 seconds | X via Grok adds ~2-3 seconds |
| 5 platforms (no X) | 5-8 seconds | Faster without AI inference |
| 3 platforms | 3-5 seconds | Quick results |

### Network Usage

- **X via Grok**: ~5-10KB request, ~2-5KB response
- **Hacker News**: ~3KB per story fetch
- **GitHub**: ~5KB per query
- **Dev.to**: ~8KB per query
- **Lobste.rs**: ~15KB RSS feed
- **RSS Feeds**: ~20-50KB per feed

**Total per report**: ~100-200KB network traffic

---

## Platform Details

### X/Twitter (via Grok)

**How it works**:
- Uses xAI Grok API with real-time X access
- Grok model: grok-3
- Returns 10 trending posts with engagement metrics

**API Key Required**: Yes (xAI_API_KEY in config/.env)

**Cost**: ~$0.001-0.01 per request (~$5-20/month for daily use)

**Output Format**:
```markdown
1. **Title/Topic**: "AI's Role in Shaping the Future of Work"
   - **Author**: @TechInsider
   - **Engagement Metrics**: 12.3K Likes, 3.5K Retweets, 1.2M Views
   - **URL**: https://x.com/...
   - **Summary**: Brief description
```

### Hacker News

**How it works**:
- Firebase API (completely free)
- Fetches top 20 stories with >50 points
- Real-time updates

**No API Key Required**

**Output Format**:
```markdown
## 1. Story Title
**Score**: 323 points | **Comments**: 98
**Author**: username
**URL**: https://...
**Discussion**: https://news.ycombinator.com/item?id=...
**Posted**: 2025-11-24 11:03
```

### GitHub Trending

**How it works**:
- Official GitHub Search API
- Searches Python repos created in time period
- Sorted by stars

**No API Key Required** (60 requests/hour limit)

**Output Format**:
```markdown
## 1. repository-name
**Author**: username
**Stars**: 4,222
**Forks**: 156
**Language**: Python
**URL**: https://github.com/...
**Description**: Project description
**Created**: 2025-11-17
```

### Dev.to

**How it works**:
- Free public API
- Attempts to use topic as tag
- Falls back to recent articles sorted by reactions

**No API Key Required** (10 requests per 30 seconds)

**Output Format**:
```markdown
## 1. Article Title
**Reactions**: 40 ❤️ | **Comments**: 18
**Author**: Author Name (@username)
**Published**: 2025-11-20 19:15
**URL**: https://dev.to/...
**Tags**: ai, ml, python
**Reading Time**: 5 min
```

### Lobste.rs

**How it works**:
- RSS feed parsing
- Attempts to use topic as tag filter
- Fetches last week of stories

**No API Key Required**

**Output Format**:
```markdown
## 1. Story Title
**Score**: 45 points | **Comments**: 12
**Author**: username
**URL**: https://...
**Posted**: 2025-11-23 14:30
**Tags**: ai, ml, research
```

### RSS Feeds

**How it works**:
- Fetches from 3 tech news sources:
  - Ars Technica
  - The Verge
  - TechCrunch
- Filters by focus topic keywords
- Last 48 hours

**No API Key Required**

**Output Format**:
```markdown
### 1. Article Title
**URL**: https://...
**Published**: 2025-11-24 19:10
**Author**: Author Name
**Summary**: Brief article summary
**Tags**: ai, tech, news
```

---

## Configuration

### Environment Variables

Required in `config/.env`:

```bash
# X/Twitter via xAI Grok (Required for X trends)
XAI_API_KEY=xai-your-api-key-here
XAI_BASE_URL=https://api.x.ai/v1

# LM-Studio (Optional - for local AI analysis)
LMSTUDIO_BASE_URL=http://localhost:1234/v1
LMSTUDIO_MODEL=gemma-3-27b
```

**Get xAI API Key**: https://console.x.ai/

### Port Configuration

Default port: **7880**

To change port, edit `gradio_app.py`:
```python
app.launch(
    server_name="0.0.0.0",
    server_port=7880,  # Change this
    share=False,
    show_error=True
)
```

Or pass as command line argument:
```bash
# Not implemented yet - modify launch() call
```

---

## Troubleshooting

### Port Already in Use

```bash
# Check what's using port 7880
lsof -i :7880

# Kill the process
kill <PID>

# Or use a different port (edit gradio_app.py)
```

### X/Twitter Not Working

**Error**: "xAI API key not set"

**Solution**:
```bash
# Check if key is set
echo $XAI_API_KEY

# If empty, load .env
set -a; source ~/Projects/trend-monitor/config/.env; set +a

# Verify
echo $XAI_API_KEY
```

### "Module not found" Errors

```bash
# Reinstall dependencies
conda activate agentic
pip install gradio aiohttp feedparser python-dotenv
```

### Slow Generation

**Causes**:
- X via Grok enabled (adds 2-3 seconds for AI inference)
- All platforms enabled
- Network latency

**Solutions**:
- Disable X via Grok for faster results
- Select fewer platforms
- Run during off-peak hours

### Report Not Saving

**Check**:
```bash
# Verify output directory exists
ls -la ~/Projects/trend-monitor/output/

# Check permissions
ls -ld ~/Projects/trend-monitor/output/
```

**Fix**:
```bash
# Create directory if missing
mkdir -p ~/Projects/trend-monitor/output/
chmod 755 ~/Projects/trend-monitor/output/
```

---

## Advanced Usage

### Running on Different Port

Edit `gradio_app.py` line 346:
```python
server_port=7880,  # Change to your desired port
```

### Network Access

**Firewall** (if needed):
```bash
sudo ufw allow 7880/tcp
```

**Reverse Proxy** (nginx):
```nginx
location /trend-monitor/ {
    proxy_pass http://localhost:7880/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### Automation

**Run report generation via API** (future feature):
```bash
# Not yet implemented - would require API endpoint
curl -X POST http://localhost:7880/api/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI", "platforms": ["x", "hn", "github"]}'
```

---

## Best Practices

### Topic Selection

**Good Topics**:
- ✅ "artificial intelligence"
- ✅ "machine learning"
- ✅ "cybersecurity"
- ✅ "rust programming"
- ✅ "web development"

**Less Effective**:
- ❌ Too broad: "technology", "computers"
- ❌ Too specific: "rust async tokio 0.2.3 migration"
- ❌ Non-tech: "cooking", "sports"

### Platform Selection

**For Speed** (3-5 seconds):
- Hacker News + GitHub + Dev.to

**For Comprehensive Coverage** (10-15 seconds):
- All 6 platforms

**For Real-Time Social** (focus on X):
- X via Grok + Hacker News + RSS

### Cost Optimization

**Free Mode** (~$0/month):
- Disable X via Grok
- Use: HN, GitHub, Dev.to, Lobste.rs, RSS
- Still 5 excellent sources

**Paid Mode** (~$5-20/month):
- Enable X via Grok for social trends
- Run 2-3 times daily
- ~$0.001-0.01 per report

---

## Comparison to CLI

| Feature | Web UI | CLI (test_platforms.py) |
|---------|--------|-------------------------|
| **Ease of Use** | ⭐⭐⭐⭐⭐ Browser-based | ⭐⭐⭐ Command-line |
| **Configuration** | ⭐⭐⭐⭐⭐ Interactive checkboxes | ⭐⭐ Manual flags |
| **Speed** | ⭐⭐⭐⭐ ~5-15 seconds | ⭐⭐⭐⭐⭐ ~3-8 seconds |
| **Output Preview** | ⭐⭐⭐⭐⭐ In-browser | ⭐⭐⭐ Terminal/file |
| **Automation** | ⭐⭐⭐ Manual clicks | ⭐⭐⭐⭐⭐ Scriptable |
| **Accessibility** | ⭐⭐⭐⭐⭐ Network access | ⭐⭐⭐ Local only |

**Use Web UI when**:
- Quick one-off reports
- Showing to non-technical users
- Testing different configurations

**Use CLI when**:
- Automated scheduled reports
- Batch processing
- Integration with other scripts

---

## Future Enhancements

### Planned Features

- [ ] Save report as PDF
- [ ] Email report directly from UI
- [ ] Historical report viewer
- [ ] Trend comparison (compare two topics)
- [ ] Custom RSS feed input
- [ ] Report scheduling from UI
- [ ] API endpoint for programmatic access
- [ ] Report templates (summary, detailed, minimal)

---

## Support

**Documentation**:
- This file: `docs/GRADIO_WEBUI_GUIDE.md`
- Main README: `README.md`
- Project Summary: `PROJECT_SUMMARY.md`

**Troubleshooting**:
- Check logs: Server output in terminal
- Test platforms: `python test_platforms.py`
- Verify deps: `pip list | grep -E "gradio|aiohttp|feedparser"`

**Contact**:
- Report issues in project documentation
- Check ~/Claude_Docs/ for system-wide docs

---

**Created**: 2025-11-24
**Port**: 7880 (default)
**Status**: ✅ PRODUCTION READY
**Launch**: `./start_webui.sh`
