"""
Central config loader. Every collector/delivery module imports from here
instead of calling os.getenv() directly, so all required vars are validated
in one place at startup.
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _get(key: str, required: bool = True, default: str = "") -> str:
    val = os.getenv(key, default)
    if val:
        # Strip whitespace/newlines -- GitHub Actions secrets (and copy-pasted
        # values generally) can pick up a trailing newline, which breaks things
        # like HTTP headers that don't allow raw newlines in their values.
        val = val.strip()
    if required and not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


# GitHub
# Note: we use GH_PAT (not GITHUB_TOKEN) because GITHUB_TOKEN is a reserved
# name that GitHub Actions auto-injects into every workflow -- a custom
# secret with that same name would conflict with it.
GITHUB_TOKEN = _get("GH_PAT")
GITHUB_USERNAME = _get("GITHUB_USERNAME", default="XMGMAX")

# Kaggle
# Kaggle now supports two auth methods:
#   1. New token-based auth (KGAT_... token) via KAGGLE_API_TOKEN
#   2. Legacy username+key pair via KAGGLE_USERNAME/KAGGLE_KEY
# We support both; token-based takes priority if present.
KAGGLE_API_TOKEN = _get("KAGGLE_API_TOKEN", required=False)
KAGGLE_USERNAME = _get("KAGGLE_USERNAME", required=False)
KAGGLE_KEY = _get("KAGGLE_KEY", required=False)

# Gemini (deprecated path -- kept for reference, not used)
GEMINI_API_KEY = _get("GEMINI_API_KEY", required=False)

# Groq -- free tier, no billing required
GROQ_API_KEY = _get("GROQ_API_KEY")

# Gmail
GMAIL_ENABLED = _get("GMAIL_ENABLED", required=False, default="false").lower() == "true"

# LeetCode
LEETCODE_USERNAME = _get("LEETCODE_USERNAME", required=False)

# Telegram
TELEGRAM_BOT_TOKEN = _get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = _get("TELEGRAM_CHAT_ID")

# State file path
STATE_FILE = "last_run.json"
