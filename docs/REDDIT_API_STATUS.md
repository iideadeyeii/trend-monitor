# Reddit API Status - 2025 Verification

**Verified**: 2025-11-24

## ✅ Implementation Compatibility Confirmed

Our PRAW-based Reddit integration is **fully compatible** with current Reddit API requirements.

---

## Current Reddit API (2025)

### Authentication
- **Method**: OAuth 2.0 (required for all API access)
- **App Type**: "script" for personal use
- **Credentials Required**: Client ID + Client Secret + User-Agent

### Rate Limits
- **Free Tier**: 100 queries per minute (QPM) per OAuth client ID
- **Averaging Window**: 10 minutes (allows burst requests)
- **Unauthenticated**: Only 10 QPM (not usable for our needs)

### Pricing
- **Free tier**: < 100 QPM (our use case)
- **Paid tier**: $0.24 per 1,000 API calls (only if exceeding free tier)

### User-Agent Requirements
- **Format**: `AppName/Version by u/username`
- **Example**: `TrendMonitor/1.0 by u/yourusername`
- **Enforcement**: Reddit blocks generic user-agents like "Python/urllib"

---

## Our Implementation ✅

### PRAW Library
- **Version**: 7.7.1 (current, actively maintained)
- **OAuth 2.0**: Fully supported
- **Rate Limiting**: Automatically handled via X-Ratelimit headers
- **Auto-Sleep**: PRAW sleeps when rate limit approached (default: 5s max wait)

### Configuration
```bash
# Required environment variables
REDDIT_CLIENT_ID=your_14_char_client_id
REDDIT_CLIENT_SECRET=your_27_char_secret
REDDIT_USER_AGENT=TrendMonitor/1.0 by u/yourusername
```

### Expected Performance
- **Subreddits per run**: 2-10 typical
- **Posts per subreddit**: 10-20 typical
- **Total API calls**: ~20-200 per run
- **Run frequency**: Every 8 hours (3x daily)
- **Daily usage**: 60-600 API calls (well within 100 QPM limit)

---

## Rate Limit Management

PRAW provides automatic rate limit handling:

```python
# PRAW automatically:
# 1. Reads X-Ratelimit-Remaining header
# 2. Calculates time until reset
# 3. Sleeps if necessary (default max: 5s)
# 4. Retries request after sleep

# Optional: Check remaining quota
print(reddit.auth.limits['remaining'])
# Returns: ~60 (for free tier)
```

---

## Testing Checklist

Before first production run:

- [ ] Reddit app created at https://www.reddit.com/prefs/apps
- [ ] App type: "script" selected
- [ ] Client ID copied (14 characters under app name)
- [ ] Client Secret copied (~27 characters)
- [ ] User-Agent format verified: `AppName/Version by u/username`
- [ ] Environment variables set in `.env`
- [ ] Test run: `python -c "import asyncio; from tools.reddit_trending import fetch_reddit_trending; asyncio.run(fetch_reddit_trending(subreddits=['technology'], limit=3))"`

---

## Known Issues & Workarounds

### Issue: Rate Limit Exceeded
**Symptom**: HTTP 429 error
**Solution**:
- Reduce `limit` parameter (fewer posts per subreddit)
- Reduce number of subreddits per run
- Increase time between runs

### Issue: 401 Unauthorized
**Symptom**: Authentication failed
**Solution**:
- Verify Client ID and Secret are correct
- Check User-Agent includes your Reddit username
- Confirm app type is "script" not "web app"

### Issue: No Results Returned
**Symptom**: Empty results despite correct credentials
**Solution**:
- Lower `min_score` threshold (try 10-50)
- Try different `time_filter` (hour/day/week)
- Check subreddit name spelling (case-sensitive)

---

## References

- **PRAW Documentation**: https://praw.readthedocs.io/
- **Reddit API Docs**: https://www.reddit.com/dev/api
- **Rate Limits**: https://praw.readthedocs.io/en/stable/getting_started/ratelimits.html
- **Reddit Apps**: https://www.reddit.com/prefs/apps
- **Reddit Data API**: https://support.reddithelp.com/hc/en-us/articles/16160319875092

---

**Status**: ✅ VERIFIED - Implementation compatible with 2025 Reddit API requirements

**Last Updated**: 2025-11-24
