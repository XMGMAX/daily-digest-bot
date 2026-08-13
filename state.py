"""
Tracks when the digest last ran, so collectors can (eventually) pull only
activity since that point instead of a fixed window every time.
"""
import json
import os
from datetime import datetime, timezone
import config


def load_last_run() -> str | None:
    if not os.path.exists(config.STATE_FILE):
        return None
    try:
        with open(config.STATE_FILE) as f:
            data = json.load(f)
        return data.get("last_run")
    except (json.JSONDecodeError, KeyError):
        return None


def save_last_run(timestamp: str | None = None) -> None:
    timestamp = timestamp or datetime.now(timezone.utc).isoformat()
    with open(config.STATE_FILE, "w") as f:
        json.dump({"last_run": timestamp}, f)
