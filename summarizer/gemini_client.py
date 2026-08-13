"""
Handles the actual call to Gemini. Uses the current google-genai SDK
(not the legacy google-generativeai package) with structured JSON output
via response_schema, so we get a reliable dict back instead of parsing
free-form text.
"""
from google import genai
from google.genai import types

import config
from summarizer.prompt_template import SYSTEM_INSTRUCTION, build_prompt

MODEL_NAME = "gemini-3.6-flash"

RESPONSE_SCHEMA = {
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
}


def summarize(collector_data: dict) -> dict:
    """
    collector_data: combined dict of all four collectors' output.
    Returns a dict with highlights/momentum_note/nudge, or a fallback
    dict with an 'error' key if the call fails -- never raises, so one
    bad Gemini call doesn't kill the whole digest pipeline.
    """
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    prompt = build_prompt(collector_data)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=RESPONSE_SCHEMA,
                # Note: temperature/top_p/top_k are deprecated as of the
                # Gemini 3.x model family -- omitted intentionally, not a bug
            ),
        )
        import json
        return json.loads(response.text)
    except Exception as e:
        return {
            "highlights": [],
            "momentum_note": "",
            "nudge": "",
            "error": str(e),
        }


if __name__ == "__main__":
    # Quick manual test with fake data
    import json
    fake_data = {
        "github": {"summary_stats": {"commit_count": 3, "repos_touched": ["daily-digest-bot"]}},
        "kaggle": {"items": [{"title": "Petals to the Metal"}]},
        "leetcode": {"summary_stats": {"total_solved_by_difficulty": {"All": 116}}},
        "email": {"items": []},
    }
    result = summarize(fake_data)
    print(json.dumps(result, indent=2))
