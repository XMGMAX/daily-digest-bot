<div align="center">

# 📬 Daily Digest Bot

**AI-powered personal activity digest for GitHub, Kaggle, LeetCode, and Gmail — summarized with an LLM and delivered to Telegram.**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM%20Summarization-F55036?style=for-the-badge)
![Telegram](https://img.shields.io/badge/Telegram-Bot%20API-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-Optional%20Collector-EA4335?style=for-the-badge&logo=gmail&logoColor=white)

</div>

---

## 📌 Overview

Daily Digest Bot turns scattered career-building activity into a concise daily update. It collects recent signals from developer, data science, coding-practice, and email sources; passes the structured data to an AI summarizer; formats the result; and sends the digest to Telegram.

> **Note:** This is an AI application, not a custom model-training repository. It does not train, fine-tune, benchmark, or evaluate a custom ML model. The AI layer uses LLM-based summarization over runtime activity data.

---

## ✨ Features

| Category | What it does |
| --- | --- |
| 🐙 GitHub activity | Collects recent user events, commits, stars, forks, pull requests, and issues. |
| 🧠 Kaggle activity | Checks profile reachability and entered competitions when Kaggle credentials are configured. |
| 💻 LeetCode progress | Reads recent accepted submissions and solved-problem totals by difficulty. |
| 📧 Gmail filtering | Optionally scans unread Gmail metadata for internship, placement, interview, offer, recruiter, hiring, and assessment keywords. |
| 🤖 AI summarization | Produces structured `highlights`, `momentum_note`, and `nudge` fields from collected activity. |
| 📲 Telegram delivery | Sends a Markdown-formatted digest through the Telegram Bot API. |
| 🛡️ Fault tolerance | Wraps each collector independently so one failing source does not stop the full pipeline. |
| 🕒 State tracking | Saves `last_run.json` so future runs can filter activity by timestamp. |

---

## 🧰 Tech Stack

| Area | Technologies actually used |
| --- | --- |
| Language | Python 3 |
| Configuration | `python-dotenv`, environment variables |
| HTTP/API access | `requests` |
| GitHub integration | GitHub REST Events API, `PyGithub` dependency |
| Kaggle integration | `kaggle`, `beautifulsoup4` |
| LeetCode integration | LeetCode GraphQL endpoint via `requests` |
| Gmail integration | Gmail API, `google-api-python-client`, `google-auth-oauthlib`, OAuth token files |
| AI summarization | Groq OpenAI-compatible endpoint with `openai`; optional/deprecated Gemini client with `google-genai` |
| Delivery | Telegram Bot API |
| State | Local JSON file: `last_run.json` |

---

## 🗂️ Dataset / Runtime Inputs

This repository does **not** include a static ML dataset and does **not** define a training/testing split. Inputs are collected at runtime from external services configured through environment variables.

| Source | Input format | Preprocessing / filtering |
| --- | --- | --- |
| GitHub | JSON events from `https://api.github.com/users/{username}/events` | Filters events newer than the stored last-run timestamp; extracts commit, star, fork, pull-request, and issue activity. |
| Kaggle | Kaggle API responses and public profile HTML | Attempts authenticated competition listing; keeps competitions where `user_has_entered` is true; performs best-effort profile reachability parsing. |
| LeetCode | GraphQL JSON responses | Fetches recent accepted submissions and solved counts by difficulty; filters accepted submissions by timestamp when state exists. |
| Gmail | Gmail API message metadata | Reads unread messages only when enabled; keeps messages matching career-related subject/snippet keywords; truncates snippets to 200 characters. |

---

## 🤖 Model

No custom ML model is trained in this project.

### Active summarizer

| Item | Value |
| --- | --- |
| Provider/API style | Groq OpenAI-compatible API |
| Model name in code | `openai/gpt-oss-20b` |
| Base URL | `https://api.groq.com/openai/v1` |
| Input | Combined collector dictionary for GitHub, Kaggle, LeetCode, and Gmail |
| Output | Strict JSON schema with `highlights`, `momentum_note`, and `nudge` |
| Prompt behavior | Cite real activity details, skip empty sources, and generate one actionable nudge |

A Gemini client is also present but is marked in configuration comments as deprecated/not used by the main pipeline. It targets `gemini-3.6-flash` and uses the same summary fields through a response schema.

### Training configuration

Not applicable. The repository contains no training loop, optimizer, loss function, activation functions, regularization settings, data augmentation pipeline, model architecture, or evaluation script.

---

## 📊 Results

No offline evaluation metrics are present in the repository. There are no recorded accuracy, precision, recall, F1-score, RMSE/MAE, validation, benchmark, or confusion-matrix results.

Current runtime outputs are:

- A structured summary dictionary from the LLM summarizer.
- A Telegram API response containing `success` and either `message_id` or `error`.
- A local `last_run.json` timestamp after each digest run.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    GH[GitHub Events API] --> C[Collectors]
    KG[Kaggle API / Profile Page] --> C
    LC[LeetCode GraphQL] --> C
    GM[Gmail API Metadata] --> C
    S[last_run.json] --> C
    C --> P[Prompt Template]
    P --> LLM[Groq LLM Summarizer]
    LLM --> T[Telegram Formatter]
    T --> D[Telegram Bot API]
    D --> U[User Digest]
    C --> S
```

---

## 📁 Project Structure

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

---

## ⚙️ Installation

```bash
git clone <repository-url>
cd daily-digest-bot

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with the credentials for the integrations you want to run.

### Required environment variables

```env
GH_PAT=your_github_personal_access_token
GITHUB_USERNAME=your_github_username
GROQ_API_KEY=your_groq_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

### Optional environment variables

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

---

## ▶️ Usage

### Run the full digest pipeline

```bash
python main.py
```

### Run individual collectors

```bash
python collectors/github_collector.py
python collectors/kaggle_collector.py
python collectors/leetcode_collector.py
python collectors/email_collector.py
```

### Run module smoke tests with built-in fake data

```bash
python summarizer/groq_client.py
python delivery/telegram_sender.py
```

---

## 💡 Example Run

```bash
source venv/bin/activate
python main.py
```

Expected high-level terminal flow:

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

---

## 🖼️ Screenshots / Demo

No screenshots or hosted demo links are currently included in the repository.

Suggested future placeholder:

```md
![Telegram digest screenshot](docs/screenshots/telegram-digest.png)
```

---

## 🔄 How It Works

1. **Load configuration** — `config.py` loads `.env` values and validates required credentials.
2. **Read previous state** — `state.py` loads the previous `last_run.json` timestamp if it exists.
3. **Collect activity** — `main.py` calls the GitHub, Kaggle, LeetCode, and Gmail collectors.
4. **Normalize output** — each collector returns `source`, `items`, `summary_stats`, and `timestamp`.
5. **Handle source failures** — collector exceptions are caught individually, allowing partial digests.
6. **Summarize with AI** — `summarizer/groq_client.py` sends the combined collector data to Groq with a strict JSON schema.
7. **Deliver digest** — `delivery/telegram_sender.py` formats the summary and sends it through Telegram.
8. **Save state** — `state.py` writes the current timestamp to `last_run.json` for future filtering.

---

## 🚧 Future Improvements

- Add automated tests for collectors, summarizer fallbacks, state handling, and Telegram formatting.
- Add a GitHub Actions workflow or scheduler for reliable twice-daily execution.
- Add structured logging instead of `print` statements.
- Add a sanitized sample digest for recruiters and contributors.
- Add retry/backoff handling for external API rate limits and temporary failures.
- Add a small evaluation script that checks summary schema validity and source-grounding against fixture data.
- Add Docker support for repeatable deployment.

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make focused changes with clear commit messages.
4. Run the relevant checks.
5. Open a pull request describing the change and any setup requirements.

Please avoid committing real credentials, OAuth token files, state files, or logs.

---

## 📄 License

No license file is currently present in this repository.

---

## 👤 Author

The repository configuration uses `XMGMAX` as the default GitHub/Kaggle username. No additional author metadata is currently present.
