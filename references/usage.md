# Usage

## Helper script

```
scripts/news_api.py
```

Full path after install:

```
~/.openclaw/workspace/skills/news-trends/scripts/news_api.py
```

All commands accept `--plain` for human-readable output and `--limit N` to control result count.

---

## Tier 1 — No key required

### Hacker News

```bash
# Top stories (default 10)
scripts/news_api.py hn-top

# Top stories, limit to 5, plain text
scripts/news_api.py hn-top --limit 5 --plain

# Newest stories
scripts/news_api.py hn-new --limit 20

# Best stories (highest-rated over time)
scripts/news_api.py hn-best --limit 10
```

### Reddit

```bash
# Hot posts from a subreddit
scripts/news_api.py reddit-hot programming --limit 10

# Top posts this week
scripts/news_api.py reddit-top technology --time week --limit 10

# Top posts this month, plain text
scripts/news_api.py reddit-top worldnews --time month --limit 5 --plain

# Top posts of all time
scripts/news_api.py reddit-top MachineLearning --time all --limit 10

# Newest posts
scripts/news_api.py reddit-new python --limit 15

# Search Reddit
scripts/news_api.py reddit-search "open source AI tools" --limit 10

# Trending posts (via r/trending)
scripts/news_api.py reddit-trending --limit 10
```

---

## Tier 2 — API key required

### The Guardian

Get a free key at: https://open-platform.theguardian.com/access/

```bash
# Top headlines (all sections)
scripts/news_api.py guardian-headlines --limit 10

# Headlines from a specific section
scripts/news_api.py guardian-headlines --section technology --limit 10
scripts/news_api.py guardian-headlines --section world --limit 5 --plain
scripts/news_api.py guardian-headlines --section business

# Search Guardian articles
scripts/news_api.py guardian-search "artificial intelligence" --limit 10
scripts/news_api.py guardian-search "climate change" --limit 5 --plain
```

Common Guardian section values: `world`, `technology`, `business`, `sport`, `science`, `culture`, `politics`, `environment`, `us-news`, `uk-news`, `australia-news`

### NewsAPI

Get a free key at: https://newsapi.org/register (100 req/day free tier)

```bash
# Top headlines (US by default)
scripts/news_api.py news-headlines

# Headlines by country
scripts/news_api.py news-headlines --country gb --limit 10
scripts/news_api.py news-headlines --country au --plain

# Headlines by category
scripts/news_api.py news-headlines --category technology --limit 10
scripts/news_api.py news-headlines --category business --country us

# Both country and category
scripts/news_api.py news-headlines --country us --category science --limit 5

# Search NewsAPI
scripts/news_api.py news-search "quantum computing" --limit 10
scripts/news_api.py news-search "SpaceX" --limit 5 --plain
```

Common country codes: `us`, `gb`, `au`, `ca`, `de`, `fr`, `in`, `jp`, `za`

Categories: `technology`, `business`, `sports`, `science`, `health`, `entertainment`, `general`

---

## Digest

The digest command pulls top stories from HN, Reddit r/worldnews, and The Guardian (if a key is configured). Sources with no key are gracefully skipped.

```bash
# Morning digest, 5 items per source
scripts/news_api.py digest --limit 5

# Digest in plain text
scripts/news_api.py digest --limit 5 --plain

# Quick 3-item digest
scripts/news_api.py digest --limit 3 --plain
```

---

## Output format

**JSON (default):**

```json
{
  "ok": true,
  "source": "hacker_news",
  "type": "top",
  "count": 10,
  "stories": [
    {
      "id": 12345678,
      "title": "Show HN: My project",
      "url": "https://example.com",
      "score": 342,
      "comments": 87,
      "by": "username",
      "time": 1712345678
    }
  ]
}
```

**Error:**

```json
{
  "ok": false,
  "error": "Missing GUARDIAN_API_KEY. Add it to ...",
  "quota_hint": false
}
```

`quota_hint: true` means the free-tier request limit was hit.

---

## Notes

- HN scores and comment counts are live at fetch time
- Reddit `upvote_ratio` is a float between 0 and 1 (e.g. `0.97` = 97% upvoted)
- Guardian articles include `section` and `published` fields
- NewsAPI `description` is a short snippet; full article text is not available on the free tier
- `digest` skips Guardian silently if `GUARDIAN_API_KEY` is not set — it does not error
