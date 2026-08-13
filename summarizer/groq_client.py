"""
Handles the call to Groq (free tier, no billing card required -- this is
why we're using Groq instead of Gemini, whose free tier now requires a
linked billing account).

Groq's API is OpenAI-compatible, so we use the standard `openai` client
pointed at Groq's base URL. Uses strict JSON Schema structured outputs
(supported on openai/gpt-oss-20b) so we get a reliable dict back instead
of parsing free-form text.
"""
import json
from openai import OpenAI

import config
from summarizer.prompt_template import SYSTEM_INSTRUCTION, build_prompt

MODEL_NAME = "openai/gpt-oss-20b"
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

JSON_SCHEMA = {
    "name": "digest_summary",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {
            "highlights": {
                "type": "array",
                "items": {"type": "string"},
            },
            "momentum_note": {"type": "string"},
            "nudge": {"type": "string"},
        },
        "required": ["highlights", "momentum_note", "nudge"],
        "additionalProperties": False,
    },
}


def summarize(collector_data: dict) -> dict:
    """
    collector_data: combined dict of all four collectors' output.
    Returns a dict with highlights/momentum_note/nudge, or a fallback
    dict with an 'error' key if the call fails -- never raises, so one
    bad API call doesn't kill the whole digest pipeline.
    """
    client = OpenAI(api_key=config.GROQ_API_KEY, base_url=GROQ_BASE_URL)
    prompt = build_prompt(collector_data)

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_schema", "json_schema": JSON_SCHEMA},
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {
            "highlights": [],
            "momentum_note": "",
            "nudge": "",
            "error": str(e),
        }


if __name__ == "__main__":
    # Quick manual test with fake data
    fake_data = {
        "github": {"summary_stats": {"commit_count": 3, "repos_touched": ["daily-digest-bot"]}},
        "kaggle": {"items": [{"title": "Petals to the Metal"}]},
        "leetcode": {"summary_stats": {"total_solved_by_difficulty": {"All": 116}}},
        "email": {"items": []},
    }
    result = summarize(fake_data)
    print(json.dumps(result, indent=2))
