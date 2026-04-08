# Installation

## One-liner

```bash
wget -O setup-news-trends.sh https://raw.githubusercontent.com/komputermechanic/news-trends-openclaw-skill/main/setup-news-trends.sh && bash setup-news-trends.sh
```

The script is interactive. Choose from:

- **1) Install** — fetch skill files, select API tiers, collect keys, verify, run sample digest
- **2) Update keys** — replace Guardian and/or NewsAPI keys
- **3) Uninstall** — remove the skill and optionally remove credentials

## Skill location

```
~/.openclaw/workspace/skills/news-trends/
```

## Credentials location

```
~/.openclaw/credentials/news-trends.env
```

Format:

```text
GUARDIAN_API_KEY=your_guardian_key_here
NEWSAPI_KEY=your_newsapi_key_here
```

Both keys are optional. Tier 1 commands (Hacker News, Reddit) work with no credentials at all. The credentials file is created with `chmod 600` — readable only by the current user.

## Tier selection during install

The installer asks which tiers to configure:

| Option | Sources enabled |
|--------|----------------|
| a) Tier 1 only | Hacker News + Reddit (no keys needed) |
| b) Guardian only | + The Guardian |
| c) NewsAPI only | + NewsAPI |
| d) Both Tier 2 | + Guardian + NewsAPI |
| e) All | Everything |

## Requirements

- OpenClaw must be installed
- `wget` must be available
- `python3` and `pip` must be available
- `requests` Python package (installed automatically by the setup script)

## What the setup script does on install

1. Downloads `SKILL.md`, `_meta.json`, `scripts/news_api.py`, and reference files from GitHub
2. Runs `check_python_deps()` to verify/install the `requests` package
3. Asks which API tiers to configure
4. Collects any API keys in the terminal only (never in chat)
5. Writes `~/.openclaw/credentials/news-trends.env` with `chmod 600`
6. Verifies Tier 1 (HN) connectivity
7. Verifies any Tier 2 keys that were entered
8. Runs a sample `digest --limit 3 --plain` so you can see it working
9. Prints a ready-to-paste message to send to your agent

## Notes

- Do not ask the user to paste API keys into chat — the setup script handles credential collection securely in the terminal
- All paths use `$HOME` — works for any user, not just root
- If asked where the skill is stored, point to the skill directory and credentials file above
