"""
Pulls recent LeetCode activity for the configured user.

LeetCode has no official public REST API, but exposes a GraphQL endpoint
used by their own frontend. This is community-documented and widely used,
but unofficial -- wrapped in try/except since LeetCode can change this
endpoint's shape without notice.
"""
import requests
from datetime import datetime, timezone
import config

LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"

RECENT_SUBMISSIONS_QUERY = """
query recentAcSubmissions($username: String!, $limit: Int!) {
  recentAcSubmissionList(username: $username, limit: $limit) {
    title
    titleSlug
    timestamp
  }
}
"""

USER_STATS_QUERY = """
query userProblemsSolved($username: String!) {
  matchedUser(username: $username) {
    username
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
}
"""


def _graphql_request(query: str, variables: dict) -> dict:
    resp = requests.post(
        LEETCODE_GRAPHQL_URL,
        json={"query": query, "variables": variables},
        headers={
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com",
        },
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    if "errors" in data:
        raise ValueError(str(data["errors"]))
    return data["data"]


def collect(since_iso: str | None = None) -> dict:
    username = config.LEETCODE_USERNAME
    if not username:
        return {
            "source": "leetcode",
            "items": [],
            "summary_stats": {"error": "LEETCODE_USERNAME not set in .env"},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    since_dt = None
    if since_iso:
        since_dt = datetime.fromisoformat(since_iso.replace("Z", "+00:00"))

    items = []
    stats = {}

    try:
        recent_data = _graphql_request(RECENT_SUBMISSIONS_QUERY, {"username": username, "limit": 20})
        submissions = recent_data.get("recentAcSubmissionList", [])
        for s in submissions:
            submitted_at = datetime.fromtimestamp(int(s["timestamp"]), tz=timezone.utc)
            if since_dt and submitted_at <= since_dt:
                continue
            items.append({
                "type": "problem_solved",
                "title": s["title"],
                "slug": s["titleSlug"],
                "solved_at": submitted_at.isoformat(),
            })
    except Exception as e:
        stats["recent_submissions_error"] = str(e)

    try:
        stats_data = _graphql_request(USER_STATS_QUERY, {"username": username})
        matched_user = stats_data.get("matchedUser")
        if matched_user:
            counts = matched_user["submitStatsGlobal"]["acSubmissionNum"]
            stats["total_solved_by_difficulty"] = {c["difficulty"]: c["count"] for c in counts}
    except Exception as e:
        stats["stats_error"] = str(e)

    return {
        "source": "leetcode",
        "items": items,
        "summary_stats": stats,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    import json
    result = collect()
    print(json.dumps(result, indent=2))
