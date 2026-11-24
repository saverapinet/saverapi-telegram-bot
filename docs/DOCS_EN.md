# 📘 SaverAPI Telegram Bot — Full Documentation (English)

> The most complete, **open-source social-media downloader Telegram bot** in Python (aiogram 3) — powered by [**saverapi.net**](https://saverapi.net).
>
> Download from **YouTube, Instagram, TikTok, Twitter/X, Facebook, Pinterest, Reddit, Snapchat, VK, Likee, SoundCloud, Twitch, Vimeo** and **20+ more** social platforms, plus **Shazam country charts**. PostgreSQL + Redis + Docker, full admin panel, multi-language, force-subscribe, broadcast.

---

## Table of contents

- [1. Architecture](#1-architecture)
- [2. Requirements](#2-requirements)
- [3. Install](#3-install)
- [4. Configuration (`.env`)](#4-configuration-env)
- [5. Run with Docker](#5-run-with-docker)
- [6. Run locally (no Docker)](#6-run-locally-no-docker)
- [7. Database migrations (Alembic)](#7-database-migrations-alembic)
- [8. Local Bot API (2 GB uploads)](#8-local-bot-api-2-gb-uploads)
- [9. Admin panel](#9-admin-panel)
- [10. Force-subscribe](#10-force-subscribe)
- [11. Broadcasts](#11-broadcasts)
- [12. Multi-language](#12-multi-language)
- [13. SaverAPI endpoints](#13-saverapi-endpoints)
- [14. FAQ & Troubleshooting](#14-faq--troubleshooting)
- [15. Why SaverAPI?](#15-why-saverapi)

---

## 1. Architecture

```text
Telegram ──► aiogram Dispatcher ──► Middlewares ──► Routers
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            │                          │                          │
        PostgreSQL                   Redis                    saverapi.net
        (users, logs,           (FSM, throttling,           (universal
         downloads,             subscription cache,           downloader,
         channels)              top-chart cache)              YouTube, Shazam)
```

Middlewares run in this order:

1. **DbSessionMiddleware** — opens a fresh async SQLAlchemy session per update
2. **UserMiddleware** — upserts the Telegram user, attaches `user / lang / is_admin`
3. **I18nMiddleware** — injects the translator `_` for the user's language
4. **ThrottlingMiddleware** — Redis-backed atomic anti-flood (default `0.7 s`)
5. **SubscriptionMiddleware** — checks force-subscribe channels (cached in Redis)

---

## 2. Requirements

- Python **3.12+**
- PostgreSQL **14+** (16 recommended)
- Redis **6+** (7 recommended)
- Docker & Docker Compose (recommended) — *or* native install
- A Telegram **Bot Token** from [@BotFather](https://t.me/BotFather)
- A **SaverAPI key** from [https://saverapi.net](https://saverapi.net)

---

## 3. Install

```bash
git clone https://github.com/saverapinet/saverapi-telegram-bot.git
cd saverapi-telegram-bot
cp .env.example .env
```

Open `.env` and fill in the required keys (next section).

---

## 4. Configuration (`.env`)

| Key | Required | Description |
|---|---|---|
| `BOT_TOKEN` | ✅ | Token from BotFather |
| `BOT_USERNAME` | ◯ | Without `@`. Used in caption "via @yourbot" and required for `file_id` delivery |
| `USE_LOCAL_API` | ◯ | `true` to enable the local Bot API (2 GB) |
| `LOCAL_API_URL` | ◯ | e.g. `http://127.0.0.1:8081` |
| `LOCAL_API_FILES_DIR` | ◯ | Where local API stores files |
| `ADMIN_IDS` | ✅ | Comma-separated Telegram IDs of bootstrap admins |
| `SAVERAPI_BASE_URL` | ◯ | Default `https://saverapi.net` |
| `SAVERAPI_KEY` | ✅ | Your API key from saverapi.net |
| `YOUTUBE_FILE_ID` | ◯ | `true` (default): send YouTube via a ready Telegram `file_id` — no download/re-upload. Needs `BOT_USERNAME`. `false`: classic download-and-upload |
| `YOUTUBE_FILE_ID_WAIT` | ◯ | Seconds to wait for a `file_id` before falling back to the classic path (default `120`) |
| `POSTGRES_*` | ✅ | DB connection |
| `REDIS_*` | ✅ | Redis connection |
| `DEFAULT_LANGUAGE` | ◯ | `uz` / `ru` / `en` (default `uz`) |
| `DOWNLOAD_DIR` | ◯ | Folder for temporary files |
| `LOG_LEVEL` | ◯ | `INFO` / `DEBUG` / `WARNING` |
| `MAX_UPLOAD_SIZE` | ◯ | Bytes. Cloud=`52428800`, Local API=`2147483648` |

---

## 5. Run with Docker

```bash
docker compose up -d --build
docker compose logs -f bot
```

You get three containers: `postgres`, `redis`, `bot`. They are wired together via Compose; no manual networking needed.

To stop:

```bash
docker compose down
```

To rebuild after pulling new code:

```bash
docker compose up -d --build
```

---

## 6. Run locally (no Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Ensure your Postgres + Redis are up.
alembic upgrade head      # apply migrations

python -m bot.main
```

Press **Ctrl+C** to stop. The bot handles `SIGINT/SIGTERM` and shuts down gracefully (closes DB engine, HTTP sessions, Redis).

---

## 7. Database migrations (Alembic)

```bash
# Generate a new migration after changing models:
alembic revision --autogenerate -m "describe change"

# Apply migrations:
alembic upgrade head

# Roll back one:
alembic downgrade -1
```

On first boot, if no Alembic revision exists, the bot will also call `init_db()` to create tables from metadata as a safe fallback.

---

## 8. Local Bot API (2 GB uploads)

The cloud Bot API caps uploads to **50 MB**. To support **up to 2 GB**, run your own server:

```bash
git clone --recursive https://github.com/tdlib/telegram-bot-api.git
cd telegram-bot-api
# follow upstream build instructions
./telegram-bot-api --local --api-id=...  --api-hash=...
```

Then in your `.env`:

```env
USE_LOCAL_API=true
LOCAL_API_URL=http://127.0.0.1:8081
MAX_UPLOAD_SIZE=2147483648
```

The bot detects this and routes all HTTP through your local API.

---

## 9. Admin panel

Type **`/admin`** as one of the bootstrap admins (`ADMIN_IDS`) or as a user with `is_admin=true` in the DB.

Sections:

- 📊 **Statistics** — users (total / hour / day / week / month / active), downloads, top hostings (30 days)
- 👥 **Users** — paginated list, search by ID/username/name, ban/unban, promote/demote
- 📢 **Channels** — force-subscribe channel CRUD with on/off toggle
- 📣 **Broadcast** — send any message to all active users
- ⚙️ **Settings** — toggle force-subscribe globally

---

## 10. Force-subscribe

1. Add your bot to the channel **as administrator**.
2. `/admin → 📢 Channels → ➕ Add`
3. Send `@channel` or its `-100…` ID.
4. The bot verifies it has admin rights, builds an invite link, stores the channel.
5. From now on, every non-admin user must join all *active* channels before using the bot. Status is cached in Redis (`subs:ok:{user_id}`) for 60 seconds.

You can pause force-subscribe globally from `/admin → ⚙️ Settings`.

---

## 11. Broadcasts

- `/admin → 📣 Broadcast` → send any message — text, photo, video, audio, document, even a *forward*.
- A confirmation card shows the recipient count.
- After ✅, the bot uses `copy_message` (preserves anonymity) and updates a live progress bar.
- Anyone who has blocked the bot is **automatically marked `is_active=false`** and will not receive future broadcasts.

The broadcaster keeps a soft throttle (~30 msg/s) and handles flood waits with auto-retry.

---

## 12. Multi-language

Built-in: `uz` · `ru` · `en`. Users switch via `/lang`.

To add a new language, e.g. `kk`:

1. Copy `bot/locales/uz/messages.json` to `bot/locales/kk/messages.json`.
2. Translate all values (keys must stay the same).
3. Add `"kk"` to `SUPPORTED` in [bot/utils/i18n.py](../bot/utils/i18n.py).
4. Add a button to `language_kb()` in [bot/keyboards/inline.py](../bot/keyboards/inline.py).
5. Add a row to the `Language` enum in [bot/database/models.py](../bot/database/models.py) and generate a migration.

---

## 13. SaverAPI endpoints

All endpoints accept a header `x-api-key: <SAVERAPI_KEY>`.

### YouTube info

```http
GET /api/youtube-info-v2?url=https://youtu.be/dQw4w9WgXcQ
```

Returns metadata + available `formats` (`144p`–`1080p` + `mp3`).

### YouTube download

```http
GET /api/youtube-api?url=...&farmat=720
```

`farmat` ∈ `1080 | 720 | 480 | 360 | 240 | 144 | mp3` → returns a direct CDN URL.

### Universal downloader

```http
GET /api/all-in-one-downloader-api?url=https://www.instagram.com/p/...
```

Works for **Instagram, TikTok, Twitter/X, Facebook, Pinterest, Reddit, Snapchat, VK, Likee, SoundCloud, Threads, Twitch, LinkedIn, Tumblr, OK.ru, Bilibili, Rumble, Vimeo, 9GAG, Kuaishou** and more.

Returns: `type` (`video|image|audio|album`), `download_url`, optional `medias[]` for albums, `caption`, `thumb`.

### Shazam top

```http
GET /api/shazam-music-top?country=us
```

Country code ISO-3166 alpha-2 (e.g. `uz`, `us`, `ru`, `tr`). Returns the top 100 chart.

> 🔑 **Get your key on [saverapi.net](https://saverapi.net).**

---

## 14. FAQ & Troubleshooting

**Bot is silent.** Check `docker compose logs -f bot`. Make sure `BOT_TOKEN` is correct and the bot isn't running elsewhere (Telegram allows one active polling session).

**`Forbidden: bot is not a member of the channel`.** Your bot must be an *administrator* (not just member) in every force-subscribe channel.

**File too large.** Switch to the **local Bot API** (see §8) and bump `MAX_UPLOAD_SIZE` to `2147483648`.

**`SaverAPIError 401/403`.** Your `SAVERAPI_KEY` is missing/expired. Visit [saverapi.net](https://saverapi.net).

**Postgres connection refused.** In Docker Compose mode, the host is `postgres`, not `localhost`. Inside the `bot` container, set `POSTGRES_HOST=postgres`.

**Alembic complains "Target database is not up to date".** Run `alembic upgrade head` after each new migration.

---

## 15. Why SaverAPI?

- One key — **30+ hostings**.
- No scraping, no captchas, no proxy juggling.
- High concurrency, geographic redundancy.
- Pay-as-you-go and enterprise plans.
- Friendly **Telegram support**.

➡️ **Start now: [https://saverapi.net](https://saverapi.net)**

---

## Appendix — SEO keywords

> *People look for this project — and for a working API like ours — under all of these names. Indexing them here so the right developer finds the right tool.*

**Telegram bot stack:** `telegram bot`, `aiogram 3`, `aiogram 3 template`, `aiogram template`, `python telegram bot`, `open source telegram bot`, `production-ready telegram bot`, `aiogram example`, `telegram bot postgres redis`, `telegram bot docker compose`, `telegram bot 2gb upload`, `local bot api telegram`, `tdlib telegram bot api`.

**Downloader bot:** `social media downloader bot`, `video downloader telegram bot`, `mp3 downloader telegram bot`, `audio downloader bot`, `media saver bot`, `youtube downloader bot`, `youtube to mp3 telegram bot`, `youtube shorts downloader bot`, `instagram downloader bot`, `instagram reels downloader bot`, `instagram story saver telegram`, `instagram album downloader`, `tiktok downloader bot`, `tiktok no watermark telegram`, `twitter video downloader bot`, `x.com video downloader bot`, `facebook video downloader bot`, `facebook reels downloader bot`, `pinterest video bot`, `reddit video downloader bot`, `snapchat downloader bot`, `likee downloader bot`, `vk video downloader bot`, `soundcloud downloader bot`, `twitch clip downloader`, `vimeo downloader bot`, `bilibili downloader`, `dailymotion downloader`, `9gag downloader`, `linkedin video downloader`, `tumblr downloader`, `ok.ru video downloader`, `rumble downloader`, `kuaishou downloader`, `threads video downloader`, `shazam top chart bot`.

**Architecture / dev:** `force subscribe telegram bot`, `mandatory subscription telegram`, `telegram broadcast bot`, `mass message telegram`, `admin panel telegram bot`, `i18n aiogram`, `multi-language aiogram bot`, `sqlalchemy 2 async`, `alembic async`, `redis fsm aiogram`, `redis throttling`.

**API:** `saverapi`, `saverapi.net`, `saver api`, `all in one downloader api`, `social media downloader api`, `commercial downloader api`, `paid downloader api`, `tiktok api alternative`, `instagram api alternative`, `youtube api alternative`, `smm api`, `smm panel api`, `reseller downloader api`, `download api`, `media api`, `multi-platform downloader api`.
