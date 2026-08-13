# Daily Digest Bot

Aggregates GitHub, Kaggle, Email, and LeetCode activity into a twice-daily
digest, summarized by Gemini and delivered via Telegram/Email.

## Status
🚧 Phase 1 complete: project scaffold + config loading.

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # then fill in your real keys
```

## Structure
```
daily-digest-bot/
├── collectors/      # GitHub, Kaggle, Email, LeetCode data pullers
├── summarizer/       # Gemini prompt + call logic
├── delivery/         # Telegram / Email senders
├── scheduler/         # GitHub Actions workflow lives here later
├── config.py          # loads + validates all env vars
├── main.py            # orchestration entrypoint
└── requirements.txt
```

## Verify setup
```bash
python main.py
```
This currently just confirms config loads correctly — collectors are
added in Phase 2.
