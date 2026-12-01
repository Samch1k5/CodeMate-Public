# CodeMate

An asynchronous Telegram assistant for programming education and code review, built with Python, aiogram, SQLite, and Anthropic Claude.

## Features

- AI-assisted explanations, code review and optimization
- Curated documentation and learning resources
- Programming-error search with generated explanations
- Referral tracking and administrator-only usage statistics
- Historical subscription/payment example (disabled without local configuration)
- Asynchronous SQLite persistence and bounded AI retries

## Architecture

- `Data/`: environment-based settings, constants and FSM states
- `Handlers/`: Telegram command and callback handlers
- `Utils/`: database operations, AI integration and search utilities
- `main.py`: application entry point

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set your own `BOT_TOKEN`, `ANTHROPIC_API_KEY`, and `PAYMENT_TOKEN` in the local environment file. A placeholder payment token is sufficient for the demo when no offer document is configured. Optionally set `CLAUDE_MODEL` to a model available to your API account and `ADMIN_ID` to your own Telegram user ID. Never commit secrets or user data.

```bash
python main.py
python -m pytest -q
```

## Privacy and limitations

This standalone portfolio edition does not include historical customer data, private contact information, the original offer document, PDFs, or legacy Git history. It does not redistribute learning materials. Messages sent to AI or error search features are transmitted to their respective external services; do not submit confidential source code or credentials. Search results depend on third-party availability.

Payment handling is a historical demonstration and is not production-ready. No offer document is bundled; invoices are disabled unless an operator explicitly provides a local `OFFER_PATH`. Do not enable payments in production without reviewing Telegram requirements, idempotency, privacy, and applicable terms. The author has not granted an open-source license by publishing this portfolio snapshot.
