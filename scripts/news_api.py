#!/usr/bin/env python3
"""
news_api.py — OpenClaw News Trends skill helper
By Komputer Mechanic — https://komputermechanic.com/

Sources:
  Tier 1 (no key): Hacker News Firebase API, Reddit public JSON
  Tier 2 (free key): The Guardian, NewsAPI
"""

import json
import os
import sys
from pathlib import Path

import requests

# ─── Constants ────────────────────────────────────────────────────────────────

HN_BASE = "https://hn.algolia.com/api/v1"
REDDIT_BASE = "https://www.reddit.com"
GUARDIAN_BASE = "https://content.guardianapis.com"
NEWSAPI_BASE = "https://newsapi.org/v2"

ENV_FILE = Path.home() / ".openclaw" / "credentials" / "news-trends.env"

REDDIT_HEADERS = {"User-Agent": "OpenClaw News Skill/1.0"}

# ─── Env loader ───────────────────────────────────────────────────────────────

def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


load_env_file(ENV_FILE)

# ─── Helpers ──────────────────────────────────────────────────────────────────

def out(data: dict) -> None:
    print(json.dumps(data, indent=2))


def fail(msg: str, quota: bool = False) -> None:
    out({"ok": False, "error": msg, "quota_hint": quota})
    sys.exit(1)


def fmt_num(n) -> str:
    try:
        n = int(n)
    except (TypeError, ValueError):
        return str(n)
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.1f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def get_guardian_key() -> str:
    key = os.environ.get("GUARDIAN_API_KEY", "")
    if not key:
        fail(
            f"Missing GUARDIAN_API_KEY. Add it to {ENV_FILE} or run the setup script.",
            quota=False,
        )
    return key


def get_newsapi_key() -> str:
    key = os.environ.get("NEWSAPI_KEY", "")
    if not key:
        fail(
            f"Missing NEWSAPI_KEY. Add it to {ENV_FILE} or run the setup script.",
            quota=False,
        )
    return key


def safe_get(url: str, params: dict = None, headers: dict = None, timeout: int = 15):
    """Perform a GET request, exit with structured error on failure."""
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=timeout)
    except requests.exceptions.ConnectionError:
        fail("Network error: could not connect. Check your internet connection.")
    except requests.exceptions.Timeout:
        fail("Request timed out. The API may be temporarily unavailable.")
    except requests.exceptions.RequestException as exc:
        fail(f"Request failed: {exc}")

    if resp.status_code == 429:
        fail("Rate limit exceeded.", quota=True)
    if resp.status_code == 401 or resp.status_code == 403:
        fail(f"Authentication error (HTTP {resp.status_code}). Check your API key.", quota=False)
    if not resp.ok:
        fail(f"API returned HTTP {resp.status_code}: {resp.text[:200]}")

    try:
        return resp.json()
    except ValueError:
        fail(f"Invalid JSON response from {url}")


# ─── Arg parser ───────────────────────────────────────────────────────────────

def parse_args(argv: list) -> tuple:
    """
    Simple positional + flag parser.
    Returns (positionals: list[str], flags: dict).
    Flags:
      --plain          → flags["plain"] = True
      --limit N        → flags["limit"] = int(N)
      --time VAL       → flags["time"] = VAL
      --section VAL    → flags["section"] = VAL
      --country VAL    → flags["country"] = VAL
      --category VAL   → flags["category"] = VAL
    """
    positionals = []
    flags = {}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--plain":
            flags["plain"] = True
        elif arg == "--limit":
            i += 1
            if i >= len(argv):
                fail("--limit requires a value")
            try:
                flags["limit"] = int(argv[i])
            except ValueError:
                fail(f"--limit value must be an integer, got: {argv[i]}")
        elif arg == "--time":
            i += 1
            if i >= len(argv):
                fail("--time requires a value")
            flags["time"] = argv[i]
        elif arg == "--section":
            i += 1
            if i >= len(argv):
                fail("--section requires a value")
            flags["section"] = argv[i]
        elif arg == "--country":
            i += 1
            if i >= len(argv):
                fail("--country requires a value")
            flags["country"] = argv[i]
        elif arg == "--category":
            i += 1
            if i >= len(argv):
                fail("--category requires a value")
            flags["category"] = argv[i]
        elif arg.startswith("--"):
            fail(f"Unknown flag: {arg}")
        else:
            positionals.append(arg)
        i += 1
    return positionals, flags


# ─── HN helpers ───────────────────────────────────────────────────────────────

def hn_fetch_stories(kind: str, limit: int) -> list:
    """Fetch stories from Algolia HN API (no auth required)."""
    if kind == "top":
        # front_page tag = current HN front page
        data = safe_get(f"{HN_BASE}/search", params={"tags": "front_page", "hitsPerPage": limit})
    elif kind == "new":
        data = safe_get(f"{HN_BASE}/search_by_date", params={"tags": "story", "hitsPerPage": limit})
    elif kind == "best":
        data = safe_get(f"{HN_BASE}/search", params={"tags": "story", "numericFilters": "points>100", "hitsPerPage": limit})
    else:
        fail(f"Unknown HN story type: {kind}")

    hits = data.get("hits", [])
    return hits


def hn_plain(stories: list) -> None:
    for i, s in enumerate(stories, 1):
        title = s.get("title", "(no title)")
        score = fmt_num(s.get("points", 0))
        comments = fmt_num(s.get("num_comments", 0))
        url = s.get("url") or f"https://news.ycombinator.com/item?id={s.get('objectID')}"
        print(f"{i:>3}. [{score} pts | {comments} comments] {title}")
        print(f"     {url}")


def hn_json(stories: list, kind: str) -> None:
    items = []
    for s in stories:
        items.append({
            "id": s.get("objectID"),
            "title": s.get("title"),
            "url": s.get("url") or f"https://news.ycombinator.com/item?id={s.get('objectID')}",
            "score": s.get("points", 0),
            "comments": s.get("num_comments", 0),
            "by": s.get("author"),
            "created_at": s.get("created_at"),
        })
    out({"ok": True, "source": "hacker_news", "type": kind, "count": len(items), "stories": items})


# ─── Reddit helpers ───────────────────────────────────────────────────────────

def reddit_fetch(url: str, params: dict = None) -> list:
    data = safe_get(url, params=params, headers=REDDIT_HEADERS)
    posts = []
    try:
        for child in data["data"]["children"]:
            p = child["data"]
            posts.append(p)
    except (KeyError, TypeError):
        fail("Unexpected Reddit response structure")
    return posts


def reddit_plain(posts: list) -> None:
    for i, p in enumerate(posts, 1):
        title = p.get("title", "(no title)")
        score = fmt_num(p.get("score", 0))
        comments = fmt_num(p.get("num_comments", 0))
        sub = p.get("subreddit_name_prefixed", "")
        permalink = "https://www.reddit.com" + p.get("permalink", "")
        print(f"{i:>3}. [{score} pts | {comments} comments] {title}")
        print(f"     {sub}  {permalink}")


def reddit_json(posts: list, source_label: str) -> list:
    items = []
    for p in posts:
        items.append({
            "id": p.get("id"),
            "title": p.get("title"),
            "subreddit": p.get("subreddit"),
            "score": p.get("score", 0),
            "upvote_ratio": p.get("upvote_ratio"),
            "comments": p.get("num_comments", 0),
            "url": p.get("url"),
            "permalink": "https://www.reddit.com" + p.get("permalink", ""),
            "author": p.get("author"),
            "created_utc": p.get("created_utc"),
            "flair": p.get("link_flair_text"),
        })
    return items


# ─── Command handlers ─────────────────────────────────────────────────────────

def cmd_hn(kind: str, flags: dict) -> None:
    limit = flags.get("limit", 10)
    stories = hn_fetch_stories(kind, limit)
    if flags.get("plain"):
        hn_plain(stories)
    else:
        hn_json(stories, kind)


def cmd_reddit_hot(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: reddit-hot <subreddit> [--limit N]")
    subreddit = positionals[0]
    limit = flags.get("limit", 10)
    posts = reddit_fetch(
        f"{REDDIT_BASE}/r/{subreddit}/hot.json",
        params={"limit": limit},
    )
    if flags.get("plain"):
        reddit_plain(posts)
    else:
        items = reddit_json(posts, "reddit_hot")
        out({"ok": True, "source": "reddit", "type": "hot", "subreddit": subreddit, "count": len(items), "posts": items})


def cmd_reddit_top(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: reddit-top <subreddit> [--limit N] [--time day|week|month|year|all]")
    subreddit = positionals[0]
    limit = flags.get("limit", 10)
    timeframe = flags.get("time", "day")
    valid_times = {"day", "week", "month", "year", "all"}
    if timeframe not in valid_times:
        fail(f"--time must be one of: {', '.join(sorted(valid_times))}")
    posts = reddit_fetch(
        f"{REDDIT_BASE}/r/{subreddit}/top.json",
        params={"limit": limit, "t": timeframe},
    )
    if flags.get("plain"):
        reddit_plain(posts)
    else:
        items = reddit_json(posts, "reddit_top")
        out({"ok": True, "source": "reddit", "type": "top", "subreddit": subreddit, "timeframe": timeframe, "count": len(items), "posts": items})


def cmd_reddit_new(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: reddit-new <subreddit> [--limit N]")
    subreddit = positionals[0]
    limit = flags.get("limit", 10)
    posts = reddit_fetch(
        f"{REDDIT_BASE}/r/{subreddit}/new.json",
        params={"limit": limit},
    )
    if flags.get("plain"):
        reddit_plain(posts)
    else:
        items = reddit_json(posts, "reddit_new")
        out({"ok": True, "source": "reddit", "type": "new", "subreddit": subreddit, "count": len(items), "posts": items})


def cmd_reddit_search(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: reddit-search <query> [--limit N]")
    query = " ".join(positionals)
    limit = flags.get("limit", 10)
    posts = reddit_fetch(
        f"{REDDIT_BASE}/search.json",
        params={"q": query, "limit": limit, "sort": "relevance"},
    )
    if flags.get("plain"):
        reddit_plain(posts)
    else:
        items = reddit_json(posts, "reddit_search")
        out({"ok": True, "source": "reddit", "type": "search", "query": query, "count": len(items), "posts": items})


def cmd_reddit_trending(flags: dict) -> None:
    limit = flags.get("limit", 10)
    # Reddit's trending subreddits are surfaced via r/trending
    posts = reddit_fetch(
        f"{REDDIT_BASE}/r/trending/hot.json",
        params={"limit": limit},
    )
    if flags.get("plain"):
        print("Trending on Reddit (via r/trending):")
        reddit_plain(posts)
    else:
        items = reddit_json(posts, "reddit_trending")
        out({"ok": True, "source": "reddit", "type": "trending", "count": len(items), "posts": items})


def cmd_guardian_headlines(flags: dict) -> None:
    key = get_guardian_key()
    limit = flags.get("limit", 10)
    section = flags.get("section")
    params = {
        "api-key": key,
        "page-size": limit,
        "order-by": "newest",
        "show-fields": "headline,shortUrl,sectionName",
    }
    if section:
        params["section"] = section
    data = safe_get(f"{GUARDIAN_BASE}/search", params=params)

    try:
        results = data["response"]["results"]
    except (KeyError, TypeError):
        if data.get("response", {}).get("status") == "error":
            msg = data["response"].get("message", "Guardian API error")
            is_quota = "quota" in msg.lower() or "limit" in msg.lower()
            fail(msg, quota=is_quota)
        fail("Unexpected Guardian API response structure")

    if flags.get("plain"):
        for i, r in enumerate(results, 1):
            title = r.get("fields", {}).get("headline") or r.get("webTitle", "(no title)")
            sec = r.get("sectionName", "")
            url = r.get("fields", {}).get("shortUrl") or r.get("webUrl", "")
            print(f"{i:>3}. [{sec}] {title}")
            print(f"     {url}")
    else:
        items = []
        for r in results:
            items.append({
                "id": r.get("id"),
                "title": r.get("fields", {}).get("headline") or r.get("webTitle"),
                "section": r.get("sectionName"),
                "url": r.get("fields", {}).get("shortUrl") or r.get("webUrl"),
                "published": r.get("webPublicationDate"),
            })
        out({"ok": True, "source": "guardian", "type": "headlines", "section": section, "count": len(items), "articles": items})


def cmd_guardian_search(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: guardian-search <query> [--limit N]")
    key = get_guardian_key()
    query = " ".join(positionals)
    limit = flags.get("limit", 10)
    params = {
        "api-key": key,
        "q": query,
        "page-size": limit,
        "show-fields": "headline,shortUrl,sectionName",
    }
    data = safe_get(f"{GUARDIAN_BASE}/search", params=params)

    try:
        results = data["response"]["results"]
    except (KeyError, TypeError):
        if data.get("response", {}).get("status") == "error":
            msg = data["response"].get("message", "Guardian API error")
            is_quota = "quota" in msg.lower() or "limit" in msg.lower()
            fail(msg, quota=is_quota)
        fail("Unexpected Guardian API response structure")

    if flags.get("plain"):
        print(f"Guardian search results for: {query}")
        for i, r in enumerate(results, 1):
            title = r.get("fields", {}).get("headline") or r.get("webTitle", "(no title)")
            sec = r.get("sectionName", "")
            url = r.get("fields", {}).get("shortUrl") or r.get("webUrl", "")
            print(f"{i:>3}. [{sec}] {title}")
            print(f"     {url}")
    else:
        items = []
        for r in results:
            items.append({
                "id": r.get("id"),
                "title": r.get("fields", {}).get("headline") or r.get("webTitle"),
                "section": r.get("sectionName"),
                "url": r.get("fields", {}).get("shortUrl") or r.get("webUrl"),
                "published": r.get("webPublicationDate"),
            })
        out({"ok": True, "source": "guardian", "type": "search", "query": query, "count": len(items), "articles": items})


def cmd_news_headlines(flags: dict) -> None:
    key = get_newsapi_key()
    limit = flags.get("limit", 10)
    country = flags.get("country", "us")
    category = flags.get("category")
    params = {
        "apiKey": key,
        "pageSize": limit,
        "country": country,
    }
    if category:
        params["category"] = category
    data = safe_get(f"{NEWSAPI_BASE}/top-headlines", params=params)

    if data.get("status") == "error":
        msg = data.get("message", "NewsAPI error")
        is_quota = "rate" in msg.lower() or "limit" in msg.lower() or "quota" in msg.lower()
        fail(msg, quota=is_quota)

    articles = data.get("articles", [])

    if flags.get("plain"):
        for i, a in enumerate(articles, 1):
            title = a.get("title", "(no title)")
            source = a.get("source", {}).get("name", "")
            url = a.get("url", "")
            print(f"{i:>3}. [{source}] {title}")
            print(f"     {url}")
    else:
        items = []
        for a in articles:
            items.append({
                "title": a.get("title"),
                "source": a.get("source", {}).get("name"),
                "url": a.get("url"),
                "description": a.get("description"),
                "published": a.get("publishedAt"),
                "author": a.get("author"),
            })
        out({"ok": True, "source": "newsapi", "type": "headlines", "country": country, "category": category, "count": len(items), "articles": items})


def cmd_news_search(positionals: list, flags: dict) -> None:
    if not positionals:
        fail("Usage: news-search <query> [--limit N]")
    key = get_newsapi_key()
    query = " ".join(positionals)
    limit = flags.get("limit", 10)
    params = {
        "apiKey": key,
        "q": query,
        "pageSize": limit,
        "sortBy": "relevancy",
    }
    data = safe_get(f"{NEWSAPI_BASE}/everything", params=params)

    if data.get("status") == "error":
        msg = data.get("message", "NewsAPI error")
        is_quota = "rate" in msg.lower() or "limit" in msg.lower() or "quota" in msg.lower()
        fail(msg, quota=is_quota)

    articles = data.get("articles", [])

    if flags.get("plain"):
        print(f"NewsAPI search results for: {query}")
        for i, a in enumerate(articles, 1):
            title = a.get("title", "(no title)")
            source = a.get("source", {}).get("name", "")
            url = a.get("url", "")
            print(f"{i:>3}. [{source}] {title}")
            print(f"     {url}")
    else:
        items = []
        for a in articles:
            items.append({
                "title": a.get("title"),
                "source": a.get("source", {}).get("name"),
                "url": a.get("url"),
                "description": a.get("description"),
                "published": a.get("publishedAt"),
                "author": a.get("author"),
            })
        out({"ok": True, "source": "newsapi", "type": "search", "query": query, "count": len(items), "articles": items})


def cmd_digest(flags: dict) -> None:
    """Morning digest: top stories from HN + Reddit worldnews + Guardian.
    Tier-2 sources are gracefully skipped if keys are not configured."""
    limit = flags.get("limit", 5)
    plain = flags.get("plain", False)
    digest = {"ok": True, "type": "digest", "sections": {}}
    plain_lines = ["=== Morning News Digest ===", ""]

    # ── Hacker News ───────────────────────────────────────────────────────────
    try:
        hn_stories = hn_fetch_stories("top", limit)
        hn_items = []
        for s in hn_stories:
            hn_items.append({
                "title": s.get("title"),
                "url": s.get("url") or f"https://news.ycombinator.com/item?id={s.get('objectID')}",
                "score": s.get("points", 0),
                "comments": s.get("num_comments", 0),
            })
        digest["sections"]["hacker_news"] = {"ok": True, "stories": hn_items}
        if plain:
            plain_lines.append(f"-- Hacker News Top {limit} --")
            for i, s in enumerate(hn_items, 1):
                plain_lines.append(f"  {i}. [{fmt_num(s['score'])} pts] {s['title']}")
                plain_lines.append(f"     {s['url']}")
            plain_lines.append("")
    except SystemExit:
        digest["sections"]["hacker_news"] = {"ok": False, "error": "Failed to fetch HN stories"}
        if plain:
            plain_lines.append("-- Hacker News: unavailable --")
            plain_lines.append("")

    # ── Reddit worldnews ──────────────────────────────────────────────────────
    try:
        wn_posts = reddit_fetch(
            f"{REDDIT_BASE}/r/worldnews/hot.json",
            params={"limit": limit},
        )
        wn_items = reddit_json(wn_posts, "reddit_hot")
        digest["sections"]["reddit_worldnews"] = {"ok": True, "posts": wn_items}
        if plain:
            plain_lines.append(f"-- Reddit r/worldnews Top {limit} --")
            for i, p in enumerate(wn_items, 1):
                plain_lines.append(f"  {i}. [{fmt_num(p['score'])} pts] {p['title']}")
                plain_lines.append(f"     {p['permalink']}")
            plain_lines.append("")
    except SystemExit:
        digest["sections"]["reddit_worldnews"] = {"ok": False, "error": "Failed to fetch Reddit worldnews"}
        if plain:
            plain_lines.append("-- Reddit worldnews: unavailable --")
            plain_lines.append("")

    # ── The Guardian (optional — skip if no key) ──────────────────────────────
    guardian_key = os.environ.get("GUARDIAN_API_KEY", "")
    if guardian_key:
        try:
            params = {
                "api-key": guardian_key,
                "page-size": limit,
                "order-by": "newest",
                "show-fields": "headline,shortUrl",
            }
            data = safe_get(f"{GUARDIAN_BASE}/search", params=params)
            results = data.get("response", {}).get("results", [])
            g_items = []
            for r in results:
                g_items.append({
                    "title": r.get("fields", {}).get("headline") or r.get("webTitle"),
                    "section": r.get("sectionName"),
                    "url": r.get("fields", {}).get("shortUrl") or r.get("webUrl"),
                    "published": r.get("webPublicationDate"),
                })
            digest["sections"]["guardian"] = {"ok": True, "articles": g_items}
            if plain:
                plain_lines.append(f"-- The Guardian Top {limit} --")
                for i, a in enumerate(g_items, 1):
                    plain_lines.append(f"  {i}. [{a.get('section', '')}] {a['title']}")
                    plain_lines.append(f"     {a['url']}")
                plain_lines.append("")
        except SystemExit:
            digest["sections"]["guardian"] = {"ok": False, "error": "Failed to fetch Guardian headlines"}
            if plain:
                plain_lines.append("-- The Guardian: unavailable --")
                plain_lines.append("")
    else:
        digest["sections"]["guardian"] = {"ok": False, "skipped": True, "reason": "No GUARDIAN_API_KEY configured"}
        if plain:
            plain_lines.append("-- The Guardian: skipped (no API key) --")
            plain_lines.append("")

    if plain:
        print("\n".join(plain_lines))
    else:
        out(digest)


# ─── Usage ────────────────────────────────────────────────────────────────────

USAGE = """Usage: news_api.py <command> [args] [--plain] [--limit N]

Tier 1 (no key required):
  hn-top [--limit N]                          HN top stories (default 10)
  hn-new [--limit N]                          HN newest stories
  hn-best [--limit N]                         HN best stories
  reddit-hot <subreddit> [--limit N]          Hot posts from subreddit
  reddit-top <subreddit> [--limit N]          Top posts (--time day|week|month|year|all)
    [--time day|week|month|year|all]
  reddit-new <subreddit> [--limit N]          Newest posts
  reddit-search <query> [--limit N]           Search all of Reddit
  reddit-trending [--limit N]                 Trending posts from r/trending

Tier 2 (API key required — see setup script):
  guardian-headlines [--section SECTION]      Guardian top headlines
    [--limit N]
  guardian-search <query> [--limit N]         Search Guardian articles
  news-headlines [--country CODE]             NewsAPI top headlines
    [--category CATEGORY] [--limit N]
  news-search <query> [--limit N]             NewsAPI article search

Digest:
  digest [--limit N]                          Morning digest (HN + worldnews + Guardian)

Flags:
  --plain       Human-readable output instead of JSON
  --limit N     Number of results (default 10)
"""


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) < 2:
        print(USAGE, file=sys.stderr)
        sys.exit(2)

    cmd = sys.argv[1]
    positionals, flags = parse_args(sys.argv[2:])

    if cmd == "hn-top":
        cmd_hn("top", flags)

    elif cmd == "hn-new":
        cmd_hn("new", flags)

    elif cmd == "hn-best":
        cmd_hn("best", flags)

    elif cmd == "reddit-hot":
        cmd_reddit_hot(positionals, flags)

    elif cmd == "reddit-top":
        cmd_reddit_top(positionals, flags)

    elif cmd == "reddit-new":
        cmd_reddit_new(positionals, flags)

    elif cmd == "reddit-search":
        cmd_reddit_search(positionals, flags)

    elif cmd == "reddit-trending":
        cmd_reddit_trending(flags)

    elif cmd == "guardian-headlines":
        cmd_guardian_headlines(flags)

    elif cmd == "guardian-search":
        cmd_guardian_search(positionals, flags)

    elif cmd == "news-headlines":
        cmd_news_headlines(flags)

    elif cmd == "news-search":
        cmd_news_search(positionals, flags)

    elif cmd == "digest":
        cmd_digest(flags)

    else:
        print(f"Unknown command: {cmd}\n", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
