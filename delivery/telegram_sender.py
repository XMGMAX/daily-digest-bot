"""
Sends the digest via Telegram Bot API. Reuses the same TELEGRAM_BOT_TOKEN /
TELEGRAM_CHAT_ID pattern from your kaggle-notify project.

Telegram's Bot API is a simple POST to api.telegram.org -- no SDK needed,
just requests.
"""
import requests
import config

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def _format_digest(summary: dict, collector_data: dict) -> str:
    """
    Builds a Markdown-formatted message from the summarizer output.
    Telegram uses its own Markdown flavor -- keep formatting simple
    (bold/italic only) to avoid parse errors on special characters.
    """
    lines = ["*📋 Daily Digest*", ""]

    highlights = summary.get("highlights", [])
    if highlights:
        lines.append("*Highlights:*")
        for h in highlights:
            lines.append(f"• {h}")
        lines.append("")

    momentum = summary.get("momentum_note", "")
    if momentum:
        lines.append(f"*Momentum:* {momentum}")
        lines.append("")

    nudge = summary.get("nudge", "")
    if nudge:
        lines.append(f"*Nudge:* {nudge}")

    error = summary.get("error")
    if error:
        lines.append("")
        lines.append(f"⚠️ _Summarizer error: {error[:200]}_")

    return "\n".join(lines)


def send(summary: dict, collector_data: dict | None = None) -> dict:
    """
    Sends the formatted digest to Telegram. Returns a dict with 'success'
    bool and either 'message_id' or 'error', so the orchestrator can log
    delivery failures without crashing the whole pipeline.
    """
    message = _format_digest(summary, collector_data or {})
    url = TELEGRAM_API_URL.format(token=config.TELEGRAM_BOT_TOKEN)

    try:
        resp = requests.post(
            url,
            json={
                "chat_id": config.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "Markdown",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        return {"success": True, "message_id": data["result"]["message_id"]}
    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    # Quick manual test with fake summary data
    import json
    fake_summary = {
        "highlights": [
            "Made 3 commits to repo daily-digest-bot.",
            "Solved 116 LeetCode problems (total).",
        ],
        "momentum_note": "Steady daily commit streak.",
        "nudge": "Tackle a new medium-difficulty LeetCode problem this week.",
    }
    result = send(fake_summary)
    print(json.dumps(result, indent=2))
