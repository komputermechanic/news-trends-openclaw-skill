# Quota & Rate Limits

## Tier 1 — No key, no quota

| Source | Limit | Notes |
|--------|-------|-------|
| Hacker News | None (public Firebase API) | Very reliable; used by millions |
| Reddit public JSON | ~60 req/min per IP (unauthenticated) | Uses `User-Agent: OpenClaw News Skill/1.0` |

Tier 1 sources are free and open. You will not hit a quota under normal agent usage.

If Reddit returns a 429, wait a minute before retrying. The skill will surface this as `{"ok": false, "quota_hint": true}`.

---

## Tier 2 — Free API keys with limits

### The Guardian

| Item | Value |
|------|-------|
| Free tier | 12 requests/second, 5,000 requests/day |
| Key type | Open Platform developer key |
| Get a key | https://open-platform.theguardian.com/access/ |
| Quota error | HTTP 429 or message containing "quota" |

The Guardian free tier is very generous. Under normal agent usage you will not approach the daily limit.

If `quota_hint: true` is returned:
- You have exceeded 5,000 requests in the current UTC day
- Wait until the next UTC midnight for the limit to reset
- Consider caching results for frequently repeated queries

### NewsAPI

| Item | Value |
|------|-------|
| Free tier | 100 requests/day |
| Key type | Developer API key |
| Get a key | https://newsapi.org/register |
| Quota error | HTTP 429 or `status: "error"` with rate-limit message |
| Upgrade | https://newsapi.org/pricing |

NewsAPI's free tier is the most restrictive. 100 requests/day means:

- ~4 requests/hour if spread evenly
- Prefer `--limit` values of 10–20 to get more per request
- Use `guardian-search` or `reddit-search` as fallback when quota is hit
- The free tier also restricts news to headlines published within the last month

If `quota_hint: true` is returned from a NewsAPI command:
- The 100 req/day limit has been reached
- Limit resets at midnight UTC
- Switch to Tier 1 or Guardian commands until the reset

---

## Quota detection

The script detects quota issues and returns:

```json
{"ok": false, "error": "Rate limit exceeded.", "quota_hint": true}
```

When `quota_hint` is `true`, advise the user:
- Which source hit the limit
- When it resets (typically UTC midnight)
- Which alternative sources are available
- Whether upgrading makes sense (NewsAPI paid tiers start at ~$449/month)

---

## Best practices

1. Use `digest` with a modest `--limit` (3–5) to bundle multiple sources into one run
2. Prefer `hn-top`, `hn-best`, and `reddit-hot` for zero-quota browsing
3. Cache or store results when the same headlines are needed multiple times in a session
4. For search-heavy workflows, Guardian is a better choice than NewsAPI on the free tier
5. Do not loop over large result sets — use `--limit` to fetch only what is needed

---

## Error reference

| Error message | Likely cause | Fix |
|---------------|-------------|-----|
| `Missing GUARDIAN_API_KEY` | No key in env file | Run setup script, option 2 |
| `Missing NEWSAPI_KEY` | No key in env file | Run setup script, option 2 |
| `Rate limit exceeded.` | Free tier quota hit | Wait for UTC midnight reset |
| `Authentication error (HTTP 401)` | Invalid key | Re-enter key via setup option 2 |
| `Authentication error (HTTP 403)` | Key blocked or wrong plan | Check key at API dashboard |
| `Network error` | No internet | Check connection |
| `Request timed out` | Slow API response | Retry once; check status pages |
