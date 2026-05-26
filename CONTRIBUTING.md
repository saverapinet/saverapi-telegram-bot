# Contributing

Thanks for considering a contribution to **SaverAPI Telegram Bot**! ❤️

## Quick start

1. Fork → clone → branch.
2. `pip install -r requirements.txt`.
3. Make sure `python -m bot.main` boots locally (Postgres + Redis required).
4. Commit, push, open a PR.

## Style

- Python 3.12+, type hints encouraged.
- Use `loguru` (`from loguru import logger`) — no `print()`.
- Keep messages translatable (`bot/locales/<code>/messages.json`).
- For DB changes, add an Alembic revision (`alembic revision --autogenerate -m "..."`).

## Reporting bugs

Open a GitHub issue with:

- Steps to reproduce.
- Expected vs actual behavior.
- Relevant logs (`docker compose logs bot`).
- `.env` keys you used (redact `BOT_TOKEN` and `SAVERAPI_KEY`).

## Feature ideas

We especially welcome PRs for:

- More languages (translations in `bot/locales/`).
- New hostings *exposed by SaverAPI* — wire them in `bot/services/url_detector.py`.
- Inline mode (`@yourbot <url>`).
- Web admin dashboard.

## SaverAPI

This project is built around [saverapi.net](https://saverapi.net). If you need an API for your own product, that's where you get a key.
