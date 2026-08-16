"""
Pulls recent unread Gmail activity using OAuth2 (not IMAP -- more reliable
for filtering and doesn't require an app password).

First run: opens a browser window for you to log in and grant access.
This creates token.json, which is reused on subsequent runs (no repeated
browser popups) until it expires or is revoked.

Requires credentials.json in the project root (downloaded from Google
Cloud Console -- see README for setup steps).
"""
import os
import base64
from datetime import datetime, timezone

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

import config

# Read-only scope -- this bot never sends, deletes, or modifies email
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"

# Only pull emails matching these subject/sender keywords -- keeps this
# focused on placement/internship-relevant mail rather than everything
RELEVANT_KEYWORDS = [
    "internship", "placement", "interview", "offer", "application",
    "recruiter", "hiring", "shortlisted", "assessment",
]


def _get_credentials() -> Credentials:
    creds = None

    # In CI (GitHub Actions), there's no local token.json yet on a fresh
    # checkout -- but GMAIL_TOKEN_JSON_B64 (a GitHub secret) contains the
    # same token contents, base64-encoded. Write it to disk first so the
    # rest of this function behaves identically to local runs.
    if not os.path.exists(TOKEN_FILE) and os.getenv("GMAIL_TOKEN_JSON_B64"):
        token_json = base64.b64decode(os.environ["GMAIL_TOKEN_JSON_B64"]).decode("utf-8")
        with open(TOKEN_FILE, "w") as f:
            f.write(token_json)

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"{CREDENTIALS_FILE} not found. Download it from Google Cloud "
                    "Console (APIs & Services > Credentials) and place it in the "
                    "project root."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            # prompt='consent' forces Google to always issue a refresh_token,
            # even on re-authentication -- without this, re-running the OAuth
            # flow a second time can silently omit it, which breaks headless
            # (GitHub Actions) runs later since there's no refresh path.
            creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return creds


def _is_relevant(subject: str, snippet: str) -> bool:
    text = f"{subject} {snippet}".lower()
    return any(keyword in text for keyword in RELEVANT_KEYWORDS)


def collect(since_iso: str | None = None, max_results: int = 20) -> dict:
    if not config.GMAIL_ENABLED:
        return {
            "source": "email",
            "items": [],
            "summary_stats": {"note": "GMAIL_ENABLED=false in .env, skipping"},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    items = []
    stats = {}

    try:
        creds = _get_credentials()
        service = build("gmail", "v1", credentials=creds)

        # is:unread keeps this to mail you haven't already dealt with
        results = service.users().messages().list(
            userId="me", q="is:unread", maxResults=max_results
        ).execute()
        messages = results.get("messages", [])

        for msg_ref in messages:
            msg = service.users().messages().get(
                userId="me", id=msg_ref["id"], format="metadata",
                metadataHeaders=["Subject", "From", "Date"],
            ).execute()

            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
            subject = headers.get("Subject", "(no subject)")
            sender = headers.get("From", "unknown")
            snippet = msg.get("snippet", "")

            if _is_relevant(subject, snippet):
                items.append({
                    "type": "email",
                    "subject": subject,
                    "from": sender,
                    "snippet": snippet[:200],  # don't pull full body -- privacy + token cost
                })

        stats["unread_total"] = len(messages)
        stats["relevant_count"] = len(items)

    except FileNotFoundError as e:
        stats["setup_error"] = str(e)
    except Exception as e:
        stats["error"] = str(e)

    return {
        "source": "email",
        "items": items,
        "summary_stats": stats,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


if __name__ == "__main__":
    import json
    result = collect()
    print(json.dumps(result, indent=2))
