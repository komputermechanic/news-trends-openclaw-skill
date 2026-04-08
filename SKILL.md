---
name: news-trends
description: Fetch live news and trending topics from Hacker News, Reddit, The Guardian, and NewsAPI. Use when the user wants headlines, trending stories, a morning digest, or to search news across sources. Tier 1 sources (HN, Reddit) require no API key. Tier 2 sources (Guardian, NewsAPI) require free keys.
---

# News Trends

Created by **Komputer Mechanic** — <https://komputermechanic.com/>

Use the bundled helper script for all news and trending topic requests.

## Core workflow

1. For quick trending content with no key required, use `hn-top`, `hn-best`, or `reddit-hot`
2. For a morning overview, use `digest` — it gracefully skips sources with no key configured
3. When searching across all news, prefer `guardian-search` or `news-search` if keys are available
4. Always check `{"ok": false}` responses — `quota_hint: true` means the API limit was hit
5. Never ask the user to paste API keys into chat — they are stored securely in the env file

## Commands

| Command | Description |
|---------|-------------|
| `scripts/news_api.py hn-top [--limit N]` | Hacker News top stories (default 10) |
| `scripts/news_api.py hn-new [--limit N]` | Hacker News newest stories |
| `scripts/news_api.py hn-best [--limit N]` | Hacker News best stories |
| `scripts/news_api.py reddit-hot <subreddit> [--limit N]` | Hot posts from a subreddit |
| `scripts/news_api.py reddit-top <subreddit> [--limit N] [--time day\|week\|month\|year\|all]` | Top posts from a subreddit |
| `scripts/news_api.py reddit-new <subreddit> [--limit N]` | Newest posts from a subreddit |
| `scripts/news_api.py reddit-search <query> [--limit N]` | Search all of Reddit |
| `scripts/news_api.py reddit-trending [--limit N]` | Trending posts from r/trending |
| `scripts/news_api.py guardian-headlines [--section SECTION] [--limit N]` | Guardian top headlines (requires key) |
| `scripts/news_api.py guardian-search <query> [--limit N]` | Search Guardian articles (requires key) |
| `scripts/news_api.py news-headlines [--country CODE] [--category CATEGORY] [--limit N]` | NewsAPI top headlines (requires key) |
| `scripts/news_api.py news-search <query> [--limit N]` | Search NewsAPI articles (requires key) |
| `scripts/news_api.py digest [--limit N]` | Morning digest across all available sources |

## Flags

| Flag | Description |
|------|-------------|
| `--plain` | Human-readable text output instead of JSON |
| `--limit N` | Number of results to return (default: 10) |
| `--time` | Timeframe for reddit-top: `day`, `week`, `month`, `year`, `all` |
| `--section` | Guardian section filter: `world`, `tech`, `sport`, `business`, `science`, etc. |
| `--country` | NewsAPI country code: `us`, `gb`, `au`, etc. |
| `--category` | NewsAPI category: `technology`, `business`, `sports`, `science`, `health`, `entertainment`, `general` |

## Output format

All commands return JSON by default:

```json
{"ok": true, "source": "hacker_news", "type": "top", "count": 10, "stories": [...]}
```

On error:

```json
{"ok": false, "error": "...", "quota_hint": false}
```

`quota_hint: true` means the free tier limit has been reached — advise the user to wait or upgrade.

## Credential handling

- Keys are stored at `~/.openclaw/credentials/news-trends.env`
- Format: `GUARDIAN_API_KEY=...` and/or `NEWSAPI_KEY=...`
- Tier 1 commands (HN, Reddit) never require keys
- If a Tier 2 key is missing, the script exits with `{"ok": false, "error": "Missing ..."}` — not a quota issue
- `digest` silently skips Guardian if `GUARDIAN_API_KEY` is not set
- Do not print or repeat API keys to the user

## Source notes

- **Hacker News**: public Firebase API, no auth, very reliable
- **Reddit**: public JSON endpoints, no auth, uses `User-Agent: OpenClaw News Skill/1.0`
- **The Guardian**: free key at open-platform.theguardian.com — generous rate limits
- **NewsAPI**: free tier is 100 requests/day and headline-only (no full text); set `quota_hint: true` on rate errors

## References

- `references/install.md` — installation paths and one-liner
- `references/usage.md` — command examples for every command
- `references/quota.md` — API limits and quota guidance
