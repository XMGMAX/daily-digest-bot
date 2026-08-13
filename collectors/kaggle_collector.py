"""
Pulls recent Kaggle activity for the configured user.

Kaggle's official API does NOT expose a general "activity feed" endpoint,
so this collector does two things:
  1. Uses the official kaggle API (if credentials present) to check
     competition submissions/leaderboard status for competitions you list.
  2. Falls back to lightweight scraping of the public profile page for
     notebook vote/view counts, since that's the only place this data lives.

Note: scraping is inherently fragile (breaks if Kaggle changes page structure).
Wrapped in try/except so a Kaggle failure never kills the whole digest.
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import config

KAGGLE_PROFILE_URL = "https://www.kaggle.com/{username}"


def _get_kaggle_username() -> str:
    # Falls back to GitHub username pattern if KAGGLE_USERNAME not set,
    # since MAX uses XMGMAX consistently across platforms
    return config.KAGGLE_USERNAME or "XMGMAX"


def _scrape_profile_stats(username: str) -> dict:
    """
    Best-effort scrape of public profile page for notebook/dataset counts.
    Kaggle renders profile data via JS, so a plain requests.get() often
    only sees the initial HTML shell. This is a known limitation --
    if it returns empty, that's expected, not necessarily broken.
    """
    url = KAGGLE_PROFILE_URL.format(username=username)
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.string if soup.title else None
        return {"profile_reachable": True, "page_title": title}
    except Exception as e:
        return {"profile_reachable": False, "error": str(e)}


def _mask_token(token: str) -> str:
    if not token or len(token) < 10:
        return "MISSING"
    return f"{token[:8]}...{token[-4:]} (len={len(token)})"


def _check_competitions_api() -> list:
    """
    Uses official kaggle API to list competitions. Supports both auth methods:
      - New token-based auth (KAGGLE_API_TOKEN, format KGAT_...)
      - Legacy username+key pair (KAGGLE_USERNAME/KAGGLE_KEY)
    """
    import os

    if config.KAGGLE_API_TOKEN:
        # New auth method: client reads from ~/.kaggle/access_token or env var
        os.environ["KAGGLE_API_TOKEN"] = config.KAGGLE_API_TOKEN
        print(f"[debug] Using KAGGLE_API_TOKEN: {_mask_token(config.KAGGLE_API_TOKEN)}")
    elif config.KAGGLE_USERNAME and config.KAGGLE_KEY:
        os.environ["KAGGLE_USERNAME"] = config.KAGGLE_USERNAME
        os.environ["KAGGLE_KEY"] = config.KAGGLE_KEY
        print(f"[debug] Using username/key auth: {config.KAGGLE_USERNAME}")
    else:
        print("[debug] No Kaggle credentials found in config at all")
        return []

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi

        api = KaggleApi()
        api.authenticate()
        response = api.competitions_list(sort_by="latestDeadline")
        # Newer kaggle SDK (2.x) returns an ApiListCompetitionsResponse object,
        # not a plain list -- the actual competitions live in .competitions
        competitions = response.competitions if response else []
        # Filter to competitions you've actually entered, since the raw
        # list endpoint returns ALL public competitions otherwise
        entered = [c for c in competitions if getattr(c, "user_has_entered", False)]
        return [
            {"name": c.ref, "title": c.title, "deadline": str(c.deadline), "your_rank": c.user_rank}
            for c in entered[:10]
        ]
    except Exception as e:
        return [{"error": str(e)}]


def collect(since_iso: str | None = None) -> dict:
    username = _get_kaggle_username()
    profile_stats = _scrape_profile_stats(username)
    competitions = _check_competitions_api()

    return {
        "source": "kaggle",
        "items": competitions,
        "summary_stats": {
            "username": username,
            "profile_reachable": profile_stats.get("profile_reachable", False),
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    import json
    result = collect()
    print(json.dumps(result, indent=2))
