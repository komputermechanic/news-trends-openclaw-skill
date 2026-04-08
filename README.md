# OpenClaw News Trends Skill

Created by **Komputer Mechanic** — <https://komputermechanic.com/>

Bring live news and trending topics into your OpenClaw agent. Pull headlines, search articles, browse Reddit, and get a morning digest — all from within your workspace.

---

## Installation

One command. The script handles everything.

```bash
wget -O setup-news-trends.sh https://raw.githubusercontent.com/komputermechanic/news-trends-openclaw-skill/main/setup-news-trends.sh && bash setup-news-trends.sh
```

---

## What the script does

Shows a disclaimer, then asks you to choose:

| Option | Description |
|--------|-------------|
| **1) Install** | Fetch files, pick tiers, collect keys, verify, show sample digest |
| **2) Update keys** | Replace Guardian and/or NewsAPI keys |
| **3) Uninstall** | Remove skill folder, optionally remove credentials |

During install you choose which API tiers to set up:

| Tier | Sources | Keys needed |
|------|---------|-------------|
| Tier 1 | Hacker News, Reddit | None — works immediately |
| Tier 2 | The Guardian, NewsAPI | Free keys (see below) |

---

## API sources

### Tier 1 — No signup required

**Hacker News** — public Firebase API
- Top, new, and best story feeds
- Live scores and comment counts

**Reddit** — public JSON endpoints
- Hot, top, new feeds for any subreddit
- Sitewide search
- Trending posts via r/trending

### Tier 2 — Free API keys

**The Guardian** — <https://open-platform.theguardian.com/access/>
- 5,000 requests/day on the free tier
- Headlines by section, full article search
- Sections: world, technology, business, sport, science, culture, politics, and more

**NewsAPI** — <https://newsapi.org/register>
- 100 requests/day on the free tier
- Top headlines by country and category
- Article search across 80,000+ sources

---

## Commands

### Tier 1 — No key needed

| Command | Description |
|---------|-------------|
| `news_api.py hn-top [--limit N]` | Hacker News top stories |
| `news_api.py hn-new [--limit N]` | Hacker News newest stories |
| `news_api.py hn-best [--limit N]` | Hacker News best stories |
| `news_api.py reddit-hot <sub> [--limit N]` | Hot posts from a subreddit |
| `news_api.py reddit-top <sub> [--limit N] [--time day\|week\|month\|year\|all]` | Top posts from a subreddit |
| `news_api.py reddit-new <sub> [--limit N]` | Newest posts from a subreddit |
| `news_api.py reddit-search <query> [--limit N]` | Search all of Reddit |
| `news_api.py reddit-trending [--limit N]` | Trending posts from r/trending |

### Tier 2 — API key required

| Command | Description |
|---------|-------------|
| `news_api.py guardian-headlines [--section S] [--limit N]` | Guardian top headlines |
| `news_api.py guardian-search <query> [--limit N]` | Search Guardian articles |
| `news_api.py news-headlines [--country C] [--category C] [--limit N]` | NewsAPI top headlines |
| `news_api.py news-search <query> [--limit N]` | Search NewsAPI articles |

### Digest

| Command | Description |
|---------|-------------|
| `news_api.py digest [--limit N]` | Morning digest from HN + Reddit worldnews + Guardian |

The digest gracefully skips any source that has no key configured.

---

## Flags

| Flag | Description |
|------|-------------|
| `--plain` | Human-readable output instead of JSON |
| `--limit N` | Number of results (default: 10) |
| `--time` | reddit-top timeframe: `day`, `week`, `month`, `year`, `all` |
| `--section` | Guardian section (e.g. `technology`, `world`, `business`) |
| `--country` | NewsAPI country code (e.g. `us`, `gb`, `au`) |
| `--category` | NewsAPI category (`technology`, `business`, `sports`, `science`, `health`, `entertainment`, `general`) |

---

## Output format

All commands return JSON by default:

```json
{
  "ok": true,
  "source": "hacker_news",
  "type": "top",
  "count": 10,
  "stories": [...]
}
```

Errors return:

```json
{
  "ok": false,
  "error": "Rate limit exceeded.",
  "quota_hint": true
}
```

`quota_hint: true` means the free-tier API limit has been hit. Check `references/quota.md` for reset times and alternatives.

---

## What gets installed

| Item | Location |
|------|----------|
| Skill files | `~/.openclaw/workspace/skills/news-trends/` |
| Helper script | `~/.openclaw/workspace/skills/news-trends/scripts/news_api.py` |
| Credentials | `~/.openclaw/credentials/news-trends.env` |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Missing GUARDIAN_API_KEY` | Run setup and choose **Update keys** |
| `Missing NEWSAPI_KEY` | Run setup and choose **Update keys** |
| `Rate limit exceeded` (quota_hint true) | Wait for UTC midnight reset; use Tier 1 in the meantime |
| `Authentication error (401/403)` | Key is wrong or expired — re-enter via **Update keys** |
| HN or Reddit commands fail | Check internet connection; these APIs require no key |
| `python3 not found` | Install Python 3 (`apt install python3` or equivalent) |
| `requests not found` | Run `pip install requests` or re-run the setup script |

---

## Requirements

- OpenClaw installed
- `wget` available
- `python3` available
- `requests` pip package (setup script installs this automatically)

---

## Quota summary

| Source | Daily limit | Reset |
|--------|-------------|-------|
| Hacker News | Unlimited | — |
| Reddit | ~60 req/min (unauthenticated) | Rolling |
| The Guardian | 5,000 req/day | UTC midnight |
| NewsAPI | 100 req/day | UTC midnight |
