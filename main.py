"""
Runs the full digest pipeline: collect from all four sources -> summarize
via Groq -> deliver via Telegram -> save state.

Each collector is wrapped independently so one source failing (e.g. Kaggle
scraping breaks, LeetCode changes their API) doesn't kill the whole run --
the digest still sends with whatever data was successfully collected.
"""
import json
import traceback

import state
from collectors import github_collector, kaggle_collector, leetcode_collector, email_collector
from summarizer import groq_client
from delivery import telegram_sender


def _safe_collect(name: str, collect_fn, since_iso: str | None) -> dict:
    """
    Runs a single collector, catching any exception so it can't take down
    the whole pipeline. Returns a standardized error shape on failure,
    matching what a normal collector returns, so downstream code doesn't
    need to special-case failures.
    """
    try:
        return collect_fn(since_iso)
    except Exception as e:
        print(f"⚠️  {name} collector failed: {e}")
        traceback.print_exc()
        return {
            "source": name,
            "items": [],
            "summary_stats": {"collector_error": str(e)},
            "timestamp": None,
        }


def run_digest():
    since_iso = state.load_last_run()
    print(f"Running digest. Last run: {since_iso or 'never (first run)'}\n")

    print("Collecting GitHub...")
    github_data = _safe_collect("github", github_collector.collect, since_iso)

    print("Collecting Kaggle...")
    kaggle_data = _safe_collect("kaggle", kaggle_collector.collect, since_iso)

    print("Collecting LeetCode...")
    leetcode_data = _safe_collect("leetcode", leetcode_collector.collect, since_iso)

    print("Collecting Email...")
    email_data = _safe_collect("email", email_collector.collect, since_iso)

    collector_data = {
        "github": github_data,
        "kaggle": kaggle_data,
        "leetcode": leetcode_data,
        "email": email_data,
    }

    print("\nSummarizing with Groq...")
    summary = groq_client.summarize(collector_data)
    if summary.get("error"):
        print(f"⚠️  Summarizer error: {summary['error']}")
    else:
        print("✅ Summary generated.")

    print("\nSending to Telegram...")
    delivery_result = telegram_sender.send(summary, collector_data)
    if delivery_result.get("success"):
        print(f"✅ Delivered. Message ID: {delivery_result['message_id']}")
    else:
        print(f"⚠️  Delivery failed: {delivery_result.get('error')}")

    state.save_last_run()
    print("\n✅ Digest run complete.")

    return {
        "collector_data": collector_data,
        "summary": summary,
        "delivery_result": delivery_result,
    }


if __name__ == "__main__":
    result = run_digest()
    print("\n--- Full result ---")
    print(json.dumps(result, indent=2, default=str))
