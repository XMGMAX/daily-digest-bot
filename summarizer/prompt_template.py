"""
Prompt template for the digest summarizer. Kept separate from the API call
logic so the prompt can be iterated on without touching gemini_client.py.
"""

SYSTEM_INSTRUCTION = """You are summarizing one person's daily activity across \
GitHub, Kaggle, LeetCode, and Email into a short, motivating digest.

Rules:
- Be specific: reference actual repo names, problem titles, competition names.
- If a source has zero activity, don't pad -- just skip it or note it briefly.
- Keep the tone encouraging but not over-the-top. No excessive exclamation points.
- The "nudge" should be one concrete, actionable suggestion based on what's missing
  or worth following up on -- not generic motivational advice.
"""


def build_prompt(collector_data: dict) -> str:
    """
    collector_data: dict with keys 'github', 'kaggle', 'leetcode', 'email',
    each containing that collector's standardized output.
    """
    return f"""Here is today's raw activity data across four sources:

GITHUB:
{collector_data.get('github', {})}

KAGGLE:
{collector_data.get('kaggle', {})}

LEETCODE:
{collector_data.get('leetcode', {})}

EMAIL:
{collector_data.get('email', {})}

Summarize this into a digest with exactly these fields:
- highlights: 3-5 bullet points, each citing a specific real detail from the data above
- momentum_note: one sentence about streaks or consistency (e.g. solving streak, commit frequency)
- nudge: one specific, actionable suggestion based on what's missing or worth following up on
"""
