# Daily Digest Bot

AI-powered personal activity digest that collects GitHub, Kaggle, LeetCode, and Gmail signals, summarizes them with an LLM, and sends the result to Telegram.

## Overview

Daily Digest Bot is a Python automation project for turning scattered career-building activity into a concise daily update. It collects recent activity from developer, data science, coding-practice, and email sources; passes the structured data to an AI summarizer; formats the output; and delivers it through Telegram.

This project is an AI application rather than a model-training repository: it does not train or evaluate a custom ML model. The AI component is an LLM-based summarization layer using Groq's OpenAI-compatible API, with a Gemini client retained as an unused/deprecated alternative.

## Features

- Collects recent GitHub Events API activity for a configured user.
- Checks Kaggle profile availability and entered competitions when Kaggle credentials are available.
- Reads recent accepted LeetCode submissions and solved-problem counts through LeetCode's GraphQL endpoint.
- Optionally scans unread Gmail messages for internship, placement, interview, offer, and hiring-related keywords.
- Summarizes all collector outputs into structured JSON fields: `highlights`, `momentum_note`, and `nudge`.
- Sends a Markdown-formatted digest through the Telegram Bot API.
- Stores the last run timestamp in `last_run.json` so collectors can filter future runs by time.
- Wraps each collector independently so one failing source does not stop the full digest pipeline.

## Tech Stack

| Area | Technologies used |
| --- | --- |
| Language | Python 3 |
| Configuration | `python-dotenv`, environment variables |
| HTTP/API access | `requests` |
| GitHub integration | GitHub REST Events API, `PyGithub` dependency |
| Kaggle integration | `kaggle` package, public profile scraping with `beautifulsoup4` |
| LeetCode integration | LeetCode GraphQL endpoint via `requests` |
| Gmail integration | Gmail API, `google-api-python-client`, `google-auth-oauthlib`, OAuth token files |
| AI summarization | Groq OpenAI-compatible endpoint with `openai`; optional/deprecated Gemini client with `google-genai` |
| Delivery | Telegram Bot API |
| State | Local JSON file (`last_run.json`) |

## Dataset

This repository does not include a static ML dataset and does not define a training/testing split. Runtime inputs are collected from external services configured by environment variables.

| Source | Input format | Notes / preprocessing |
| --- | --- | --- |
| GitHub | JSON events from `https://api.github.com/users/{username}/events` | Filters events newer than `last_run.json` when available; extracts commits, watched repositories, forks, pull requests, and issues. |
| Kaggle | Kaggle API responses and public profile HTML | Attempts authenticated competition listing; keeps competitions where `user_has_entered` is true; uses best-effort HTML parsing for profile reachability. |
| LeetCode | GraphQL JSON responses | Requests recent accepted submissions and aggregate solved counts by difficulty; filters by last run timestamp when available. |
| Gmail | Gmail API message metadata | Reads unread messages only when `GMAIL_ENABLED=true`; keeps messages whose subject or snippet contains predefined career-related keywords; truncates snippets to 200 characters. |

## Model

No custom ML model is trained in this project.

The active summarization implementation uses Groq's OpenAI-compatible API:

- **Model name in code:** `openai/gpt-oss-20b`
- **Endpoint:** `https://api.groq.com/openai/v1`
- **Input:** Combined collector dictionary containing GitHub, Kaggle, LeetCode, and email outputs.
- **Output schema:** Strict JSON schema with `highlights`, `momentum_note`, and `nudge`.
- **Prompting:** A system instruction and prompt template ask the model to cite real activity details, avoid padding empty sources, and provide one actionable nudge.

A Gemini client is also present but marked in configuration comments as deprecated/not used by the main pipeline. It targets `gemini-3.6-flash` and returns the same summary fields through a response schema.

### Training configuration

Not applicable. The repository contains no training loop, optimizer, loss function, activation functions, regularization settings, data augmentation pipeline, or model evaluation script.

## Results

No offline evaluation metrics are present in the repository. There are no recorded accuracy, precision, recall, F1-score, RMSE/MAE, validation, benchmark, or confusion-matrix results.

Current observable outputs are runtime artifacts:

- A structured summary dictionary from the LLM summarizer.
- A Telegram API delivery response containing `success` and either `message_id` or `error`.
- A local `last_run.json` timestamp after each digest run.

## Project Structure

```text
daily-digest-bot/
├── collectors/
│   ├── __init__.py
│   ├── email_collector.py
│   ├── github_collector.py
│   ├── kaggle_collector.py
│   └── leetcode_collector.py
├── delivery/
│   ├── __init__.py
│   └── telegram_sender.py
├── summarizer/
│   ├── __init__.py
│   ├── gemini_client.py
│   ├── groq_client.py
│   └── prompt_template.py
├── .env.example
├── .gitignore
├── README.md
├── config.py
├── main.py
├── requirements.txt
└── state.py
```

## Installation

```bash
git clone <repository-url>
cd daily-digest-bot

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env` with the credentials required for the integrations you want to run.

### Required environment variables

The main pipeline requires these variables at startup:

```env
GH_PAT=your_github_personal_access_token
GITHUB_USERNAME=your_github_username
GROQ_API_KEY=your_groq_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

Optional integrations:

```env
KAGGLE_API_TOKEN=your_kaggle_token
# or legacy Kaggle credentials:
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key

LEETCODE_USERNAME=your_leetcode_username

GMAIL_ENABLED=false
GEMINI_API_KEY=your_gemini_api_key_if_using_the_deprecated_gemini_client
```

For Gmail collection, place `credentials.json` in the project root. The first OAuth run creates `token.json`; both files are ignored by Git.

## Usage

Run the full digest pipeline:

```bash
python main.py
```

Run individual collectors for manual checks:

```bash
python collectors/github_collector.py
python collectors/kaggle_collector.py
python collectors/leetcode_collector.py
python collectors/email_collector.py
```

Run summarizer or Telegram sender smoke tests with the fake data included in those modules:

```bash
python summarizer/groq_client.py
python delivery/telegram_sender.py
```

## Example

A typical local run:

```bash
source venv/bin/activate
python main.py
```

Expected high-level flow in the terminal:

```text
Running digest. Last run: never (first run)
Collecting GitHub...
Collecting Kaggle...
Collecting LeetCode...
Collecting Email...

Summarizing with Groq...
Sending to Telegram...
Digest run complete.
```

## Screenshots / Demo

No screenshots or hosted demo links are currently included in the repository.

Suggested placeholder for future documentation:

```md
![Telegram digest screenshot](docs/screenshots/telegram-digest.png)
```

## How It Works

1. **Load configuration**: `config.py` loads `.env` values and validates required credentials.
2. **Read state**: `state.py` loads the previous `last_run.json` timestamp if it exists.
3. **Collect activity**: `main.py` calls GitHub, Kaggle, LeetCode, and Gmail collectors. Each collector returns a standardized dictionary with `source`, `items`, `summary_stats`, and `timestamp`.
4. **Handle failures safely**: Collector exceptions are caught individually, allowing the digest to continue with partial data.
5. **Summarize with AI**: `summarizer/groq_client.py` sends the combined collector data and prompt to Groq, requesting strict JSON output.
6. **Format and deliver**: `delivery/telegram_sender.py` converts the summary into a Markdown Telegram message and sends it via the Telegram Bot API.
7. **Save state**: `state.py` writes the current timestamp to `last_run.json` for the next run.

## Future Improvements

- Add automated tests for collectors, summarizer fallbacks, state handling, and Telegram formatting.
- Add a GitHub Actions workflow or scheduler for reliable twice-daily execution.
- Add structured logging instead of `print` statements.
- Add a sample sanitized digest output for recruiters and contributors.
- Add retry/backoff handling for external API rate limits and temporary failures.
- Add a small evaluation script that checks summary schema validity and source-grounding against fixture data.
- Add Docker support for repeatable deployment.

## Contributing

Contributions are welcome. To contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make focused changes with clear commit messages.
4. Run the relevant manual checks or tests.
5. Open a pull request describing the change and any setup requirements.

Please avoid committing real credentials, OAuth token files, state files, or logs.

## License

No license file is currently present in this repository.

## Author

The repository configuration uses `XMGMAX` as the default GitHub/Kaggle username. No additional author metadata is currently present.
