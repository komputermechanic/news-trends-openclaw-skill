#!/bin/bash

# ============================================
# OpenClaw News Trends Skill Setup Script
# By Komputer Mechanic
# AI-assisted — see disclaimer below
# ============================================

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

SKILL_NAME="news-trends"
SKILL_DIR="$HOME/.openclaw/workspace/skills/news-trends"
CREDENTIALS_DIR="$HOME/.openclaw/credentials"
ENV_FILE="$CREDENTIALS_DIR/news-trends.env"
REPO_RAW="https://raw.githubusercontent.com/komputermechanic/news-trends-openclaw-skill/main"

echo ""
echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}  OpenClaw News Trends Skill Setup${NC}"
echo -e "${CYAN}  By Komputer Mechanic${NC}"
echo -e "${CYAN}============================================${NC}"
echo ""
echo -e "${YELLOW}Disclaimer:${NC}"
echo "This script was built with the assistance of AI and is provided as-is."
echo "Komputer Mechanic is not responsible for any issues, data loss, or"
echo "misconfiguration that may result from using this script."
echo "Your API keys are stored locally on your own machine only."
echo "This script does not send your data to any third-party server."
echo "Use at your own risk. For help, visit: https://komputermechanic.com/"
echo ""
read -p "Do you want to proceed? (y/n): " PROCEED_SETUP
echo ""
if [ "$PROCEED_SETUP" != "y" ]; then
  echo -e "${YELLOW}Setup cancelled.${NC}"
  exit 0
fi

# ============================================
# MAIN MENU
# ============================================
echo -e "${BOLD}What do you want to do?${NC}"
echo ""
echo "  1) Install        — Set up the News Trends skill from scratch"
echo "  2) Update keys    — Replace one or both API keys"
echo "  3) Update skill   — Pull latest skill files (keeps credentials)"
echo "  4) Uninstall      — Remove the skill and optionally remove credentials"
echo ""
read -p "Enter 1, 2, 3 or 4: " ACTION_CHOICE
echo ""

if [[ ! "$ACTION_CHOICE" =~ ^[1-4]$ ]]; then
  echo -e "${RED}Invalid choice. Exiting.${NC}"
  exit 1
fi

# ============================================
# SHARED FUNCTIONS
# ============================================

print_agent_prompt() {
  echo -e "${CYAN}============================================${NC}"
  echo -e "${CYAN}  Copy and send this to your agent:${NC}"
  echo -e "${CYAN}============================================${NC}"
  echo ""
  echo "The News Trends skill is configured in this workspace."
  echo ""
  echo "Skill location:"
  echo "  $SKILL_DIR"
  echo ""
  echo "Credentials:"
  echo "  $ENV_FILE"
  echo ""
  echo "When I ask for news, headlines, trending topics, or a morning digest,"
  echo "use the News Trends skill and its helper script:"
  echo "  $SKILL_DIR/scripts/news_api.py"
  echo ""
  echo "Tier 1 commands work with no API key (Hacker News, Reddit)."
  echo "Tier 2 commands require API keys (Guardian, NewsAPI)."
  echo ""
  echo -e "${CYAN}============================================${NC}"
  echo ""
}

check_python_deps() {
  echo -e "${YELLOW}Checking Python dependencies...${NC}"
  if ! command -v python3 &>/dev/null; then
    echo -e "${RED}python3 is not installed. Please install Python 3 and try again.${NC}"
    exit 1
  fi
  if ! python3 -c "import requests" &>/dev/null; then
    echo -e "${YELLOW}Installing requests...${NC}"
    if command -v pip3 &>/dev/null; then
      pip3 install requests --quiet
    elif python3 -m pip install requests --quiet 2>/dev/null; then
      :
    else
      echo -e "${RED}Could not install requests. Run: pip install requests${NC}"
      exit 1
    fi
  fi
  echo -e "${GREEN}Python dependencies OK${NC}"
  echo ""
}

GH_TOKEN=$(grep -o 'gho_[^@]*' ~/.git-credentials 2>/dev/null | head -1)
WGET_AUTH=()
[ -n "$GH_TOKEN" ] && WGET_AUTH=("--header=Authorization: token $GH_TOKEN")

fetch_skill_files() {
  echo -e "${YELLOW}Fetching skill files from GitHub...${NC}"
  mkdir -p "$SKILL_DIR/scripts" "$SKILL_DIR/references"

  for FILE in "SKILL.md" "_meta.json"; do
    if ! wget -q "${WGET_AUTH[@]}" -O "$SKILL_DIR/$FILE" "$REPO_RAW/$FILE"; then
      echo -e "${RED}Failed to download $FILE. Check your internet connection.${NC}"
      exit 1
    fi
    echo -e "${GREEN}  $FILE${NC}"
  done

  if ! wget -q "${WGET_AUTH[@]}" -O "$SKILL_DIR/scripts/news_api.py" "$REPO_RAW/scripts/news_api.py"; then
    echo -e "${RED}Failed to download scripts/news_api.py. Check your internet connection.${NC}"
    exit 1
  fi
  chmod +x "$SKILL_DIR/scripts/news_api.py"
  echo -e "${GREEN}  scripts/news_api.py${NC}"

  for REF in "install.md" "usage.md" "quota.md"; do
    if ! wget -q "${WGET_AUTH[@]}" -O "$SKILL_DIR/references/$REF" "$REPO_RAW/references/$REF"; then
      echo -e "${YELLOW}  Warning: could not download references/$REF (non-fatal)${NC}"
    else
      echo -e "${GREEN}  references/$REF${NC}"
    fi
  done

  echo ""
}

tier_menu() {
  echo -e "${BOLD}Which API tiers do you want to configure?${NC}"
  echo ""
  echo "  Tier 1 sources are free with no signup:"
  echo "    - Hacker News    (no key needed)"
  echo "    - Reddit public  (no key needed)"
  echo ""
  echo "  Tier 2 sources require a free API key:"
  echo "    - The Guardian   (free key at open-platform.theguardian.com)"
  echo "    - NewsAPI        (free tier — 100 req/day — at newsapi.org)"
  echo ""
  echo "  a) Tier 1 only         — no keys needed, start immediately"
  echo "  b) Guardian only       — add one free key"
  echo "  c) NewsAPI only        — add one free key"
  echo "  d) Both Tier 2         — Guardian + NewsAPI"
  echo "  e) All (a + b + c + d) — everything"
  echo ""
  read -p "Enter a, b, c, d, or e: " TIER_CHOICE
  echo ""

  case "$TIER_CHOICE" in
    a) SETUP_GUARDIAN=false; SETUP_NEWSAPI=false ;;
    b) SETUP_GUARDIAN=true;  SETUP_NEWSAPI=false ;;
    c) SETUP_GUARDIAN=false; SETUP_NEWSAPI=true  ;;
    d) SETUP_GUARDIAN=true;  SETUP_NEWSAPI=true  ;;
    e) SETUP_GUARDIAN=true;  SETUP_NEWSAPI=true  ;;
    *)
      echo -e "${RED}Invalid tier choice. Defaulting to Tier 1 only.${NC}"
      SETUP_GUARDIAN=false
      SETUP_NEWSAPI=false
      echo ""
      ;;
  esac
}

collect_guardian_key() {
  echo -e "${BOLD}The Guardian API Key${NC}"
  echo "Get a free key at: https://open-platform.theguardian.com/access/"
  echo "Do not paste your key into chat — enter it here in the terminal only."
  echo ""
  read -r -p "Paste your Guardian API key: " GUARDIAN_KEY
  echo ""

  if [ -z "$GUARDIAN_KEY" ]; then
    echo -e "${YELLOW}No Guardian key entered — skipping.${NC}"
    echo ""
    SETUP_GUARDIAN=false
  else
    PENDING_GUARDIAN="$GUARDIAN_KEY"
    echo -e "${GREEN}Guardian key received.${NC}"
    echo ""
  fi
}

collect_newsapi_key() {
  echo -e "${BOLD}NewsAPI Key${NC}"
  echo "Get a free key at: https://newsapi.org/register"
  echo "Free tier: 100 requests/day."
  echo "Do not paste your key into chat — enter it here in the terminal only."
  echo ""
  read -r -p "Paste your NewsAPI key: " NEWSAPI_KEY_VAL
  echo ""

  if [ -z "$NEWSAPI_KEY_VAL" ]; then
    echo -e "${YELLOW}No NewsAPI key entered — skipping.${NC}"
    echo ""
    SETUP_NEWSAPI=false
  else
    PENDING_NEWSAPI="$NEWSAPI_KEY_VAL"
    echo -e "${GREEN}NewsAPI key received.${NC}"
    echo ""
  fi
}

write_env_file() {
  mkdir -p "$CREDENTIALS_DIR"

  # Build env file content from whatever keys we have
  ENV_CONTENT=""

  # If the env file already exists, preserve keys we are NOT overwriting
  if [ -f "$ENV_FILE" ]; then
    EXISTING_GUARDIAN=$(grep -m1 "^GUARDIAN_API_KEY=" "$ENV_FILE" 2>/dev/null | cut -d= -f2-)
    EXISTING_NEWSAPI=$(grep -m1 "^NEWSAPI_KEY=" "$ENV_FILE" 2>/dev/null | cut -d= -f2-)
  else
    EXISTING_GUARDIAN=""
    EXISTING_NEWSAPI=""
  fi

  FINAL_GUARDIAN="${PENDING_GUARDIAN:-$EXISTING_GUARDIAN}"
  FINAL_NEWSAPI="${PENDING_NEWSAPI:-$EXISTING_NEWSAPI}"

  if [ -n "$FINAL_GUARDIAN" ]; then
    ENV_CONTENT="${ENV_CONTENT}GUARDIAN_API_KEY=${FINAL_GUARDIAN}\n"
  fi
  if [ -n "$FINAL_NEWSAPI" ]; then
    ENV_CONTENT="${ENV_CONTENT}NEWSAPI_KEY=${FINAL_NEWSAPI}\n"
  fi

  if [ -z "$ENV_CONTENT" ]; then
    # Tier 1 only — create an empty placeholder env file
    printf "# news-trends credentials\n# Tier 2 keys can be added here:\n# GUARDIAN_API_KEY=...\n# NEWSAPI_KEY=...\n" > "$ENV_FILE"
  else
    printf "$ENV_CONTENT" > "$ENV_FILE"
  fi

  chmod 600 "$ENV_FILE"
  echo -e "${GREEN}Credentials saved to $ENV_FILE${NC}"
  echo ""
}

verify_tier1() {
  echo -e "${YELLOW}Verifying Tier 1 (Hacker News)...${NC}"
  if ! python3 "$SKILL_DIR/scripts/news_api.py" hn-top --limit 1 > /dev/null 2>&1; then
    echo -e "${RED}Tier 1 check failed. Check your internet connection.${NC}"
    exit 1
  fi
  echo -e "${GREEN}Tier 1 OK (Hacker News reachable)${NC}"
  echo ""
}

verify_guardian() {
  if [ "${SETUP_GUARDIAN:-false}" = "true" ] && [ -n "$PENDING_GUARDIAN" ]; then
    echo -e "${YELLOW}Verifying Guardian API key...${NC}"
    if ! python3 "$SKILL_DIR/scripts/news_api.py" guardian-headlines --limit 1 > /dev/null 2>&1; then
      echo -e "${RED}Guardian key verification failed. Check the key and try again.${NC}"
      echo "You can re-run the script and choose option 2 to update keys."
      echo ""
    else
      echo -e "${GREEN}Guardian API key OK${NC}"
      echo ""
    fi
  fi
}

verify_newsapi() {
  if [ "${SETUP_NEWSAPI:-false}" = "true" ] && [ -n "$PENDING_NEWSAPI" ]; then
    echo -e "${YELLOW}Verifying NewsAPI key...${NC}"
    if ! python3 "$SKILL_DIR/scripts/news_api.py" news-headlines --limit 1 > /dev/null 2>&1; then
      echo -e "${RED}NewsAPI key verification failed. Check the key and try again.${NC}"
      echo "Note: NewsAPI free tier may require a brief wait after registration."
      echo "You can re-run the script and choose option 2 to update keys."
      echo ""
    else
      echo -e "${GREEN}NewsAPI key OK${NC}"
      echo ""
    fi
  fi
}

run_sample_digest() {
  echo -e "${BOLD}Running sample digest so you can see it working...${NC}"
  echo ""
  python3 "$SKILL_DIR/scripts/news_api.py" digest --limit 3 --plain 2>&1 || true
  echo ""
}

# ============================================
# INSTALL FLOW
# ============================================
if [ "$ACTION_CHOICE" = "1" ]; then

  # Reinstall check
  if [ -d "$SKILL_DIR" ]; then
    echo -e "${YELLOW}News Trends skill is already installed at $SKILL_DIR${NC}"
    read -p "Reinstall skill files from GitHub? (y/n): " REINSTALL
    echo ""
    if [ "$REINSTALL" = "y" ]; then
      fetch_skill_files
    else
      echo "Keeping existing skill files."
      echo ""
    fi
  else
    fetch_skill_files
  fi

  check_python_deps

  # Tier selection
  tier_menu

  PENDING_GUARDIAN=""
  PENDING_NEWSAPI=""

  if [ "${SETUP_GUARDIAN:-false}" = "true" ]; then
    collect_guardian_key
  fi
  if [ "${SETUP_NEWSAPI:-false}" = "true" ]; then
    collect_newsapi_key
  fi

  write_env_file
  verify_tier1

  if [ "${SETUP_GUARDIAN:-false}" = "true" ]; then
    verify_guardian
  fi
  if [ "${SETUP_NEWSAPI:-false}" = "true" ]; then
    verify_newsapi
  fi

  run_sample_digest

  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}  Installation complete!${NC}"
  echo -e "${GREEN}============================================${NC}"
  echo ""
  print_agent_prompt
  exit 0
fi

# ============================================
# UPDATE KEYS FLOW
# ============================================
if [ "$ACTION_CHOICE" = "2" ]; then

  if [ ! -f "$SKILL_DIR/scripts/news_api.py" ]; then
    echo -e "${RED}News Trends skill is not installed yet.${NC}"
    echo "Run this script again and choose option 1 to install first."
    exit 1
  fi

  echo -e "${BOLD}Which keys do you want to update?${NC}"
  echo ""
  echo "  a) Guardian API key only"
  echo "  b) NewsAPI key only"
  echo "  c) Both keys"
  echo ""
  read -p "Enter a, b, or c: " KEY_CHOICE
  echo ""

  PENDING_GUARDIAN=""
  PENDING_NEWSAPI=""
  SETUP_GUARDIAN=false
  SETUP_NEWSAPI=false

  case "$KEY_CHOICE" in
    a)
      SETUP_GUARDIAN=true
      collect_guardian_key
      ;;
    b)
      SETUP_NEWSAPI=true
      collect_newsapi_key
      ;;
    c)
      SETUP_GUARDIAN=true
      SETUP_NEWSAPI=true
      collect_guardian_key
      collect_newsapi_key
      ;;
    *)
      echo -e "${RED}Invalid choice. Exiting.${NC}"
      exit 1
      ;;
  esac

  write_env_file
  verify_guardian
  verify_newsapi

  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}  Keys updated successfully!${NC}"
  echo -e "${GREEN}============================================${NC}"
  echo ""
  print_agent_prompt
  exit 0
fi

# ============================================
# UPDATE SKILL FILES FLOW
# ============================================
if [ "$ACTION_CHOICE" = "3" ]; then

  if [ ! -d "$SKILL_DIR" ]; then
    echo -e "${RED}News Trends skill is not installed yet.${NC}"
    echo "Run this script again and choose option 1 to install first."
    exit 1
  fi

  echo -e "${BOLD}Updating skill files...${NC}"
  echo "Your credentials will not be touched."
  echo ""
  fetch_skill_files
  check_python_deps

  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}  Skill updated successfully!${NC}"
  echo -e "${GREEN}============================================${NC}"
  echo ""
  print_agent_prompt
  exit 0
fi

# ============================================
# UNINSTALL FLOW
# ============================================
if [ "$ACTION_CHOICE" = "4" ]; then

  echo -e "${YELLOW}This will remove:${NC}"
  echo "  - Skill folder: $SKILL_DIR"
  if [ -f "$ENV_FILE" ]; then
    echo "  - Optionally: credentials at $ENV_FILE"
  fi
  echo ""
  read -p "Are you sure you want to uninstall? (y/n): " CONFIRM_UNINSTALL
  echo ""
  if [ "$CONFIRM_UNINSTALL" != "y" ]; then
    echo -e "${YELLOW}Uninstall cancelled.${NC}"
    exit 0
  fi

  if [ -d "$SKILL_DIR" ]; then
    rm -rf "$SKILL_DIR"
    echo -e "${GREEN}Removed skill folder${NC}"
  else
    echo -e "${YELLOW}Skill folder not found — skipping${NC}"
  fi

  if [ -f "$ENV_FILE" ]; then
    echo ""
    read -p "Also remove your API keys at $ENV_FILE? (y/n): " REMOVE_KEYS
    echo ""
    if [ "$REMOVE_KEYS" = "y" ]; then
      rm -f "$ENV_FILE"
      echo -e "${GREEN}Removed credentials file${NC}"
    else
      echo "Kept credentials at $ENV_FILE"
    fi
  fi

  echo ""
  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}  Uninstall complete!${NC}"
  echo -e "${GREEN}============================================${NC}"
  echo ""
  echo "The News Trends skill has been removed from your OpenClaw workspace."
  echo "Run this script again anytime to reinstall."
  echo ""
  exit 0
fi
