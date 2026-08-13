"""
Pulls recent GitHub activity for the configured user using the Events API.
Returns a standardized dict so the summarizer can treat every source the same.
"""
import requests
from datetime import datetime, timezone
import config

GITHUB_API = "https://api.github.com"


def _headers():
    return {
        "Authorization": f"token {config.GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }


def collect(since_iso: str | None = None) -> dict:
    """
    since_iso: ISO timestamp string. If provided, only events after this
    time are included. If None, returns the most recent ~30 events.
    """
    url = f"{GITHUB_API}/users/{config.GITHUB_USERNAME}/events"
    resp = requests.get(url, headers=_headers(), timeout=15)
    resp.raise_for_status()
    events = resp.json()

    since_dt = None
    if since_iso:
        since_dt = datetime.fromisoformat(since_iso.replace("Z", "+00:00"))

    items = []
    commit_count = 0
    repos_touched = set()

    for event in events:
        created_at = datetime.fromisoformat(event["created_at"].replace("Z", "+00:00"))
        if since_dt and created_at <= since_dt:
            continue

        repo_name = event["repo"]["name"]
        event_type = event["type"]

        if event_type == "PushEvent":
            commits = event["payload"].get("commits", [])
            commit_count += len(commits)
            repos_touched.add(repo_name)
            for c in commits:
                items.append({
                    "type": "commit",
                    "repo": repo_name,
                    "message": c["message"],
                })
        elif event_type == "WatchEvent":
            items.append({"type": "star_received", "repo": repo_name})
        elif event_type == "ForkEvent":
            items.append({"type": "fork", "repo": repo_name})
        elif event_type in ("PullRequestEvent", "IssuesEvent"):
            action = event["payload"].get("action")
            items.append({
                "type": event_type.replace("Event", "").lower(),
                "repo": repo_name,
                "action": action,
            })

    return {
        "source": "github",
        "items": items,
        "summary_stats": {
            "commit_count": commit_count,
            "repos_touched": list(repos_touched),
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    # Quick manual test: python collectors/github_collector.py
    import json
    result = collect()
    print(json.dumps(result, indent=2))
