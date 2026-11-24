<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <a href="https://saverapi.net"><img alt="SaverAPI Telegram Bot - YouTube Instagram TikTok downloader" src="https://saverapi.net/og.png" width="720" /></a>
</p>

<h1 align="center">SaverAPI Telegram Bot</h1>

<p align="center">
  <b>Open-source, all-in-one social media downloader Telegram bot</b><br/>
  YouTube · Instagram · TikTok · Twitter/X · Facebook · Pinterest · Likee · Reddit · Threads · Snapchat · VK · SoundCloud · Twitch · Vimeo · Dailymotion · LinkedIn · Tumblr · OK.ru · Bilibili · Rumble · 9GAG · Kuaishou · <b>30+ hostings</b><br/>
  <br/>
  Powered by <a href="https://saverapi.net"><b>saverapi.net</b></a> — one paid API key, one endpoint, every platform.
</p>

<p align="center">
  <a href="https://www.python.org/downloads/release/python-3120/"><img alt="Python 3.12" src="https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white"></a>
  <a href="https://docs.aiogram.dev/en/v3.13.1/"><img alt="aiogram 3" src="https://img.shields.io/badge/aiogram-3.13-2CA5E0?logo=telegram&logoColor=white"></a>
  <a href="https://www.postgresql.org/"><img alt="PostgreSQL 16" src="https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white"></a>
  <a href="https://redis.io/"><img alt="Redis 7" src="https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white"></a>
  <a href="https://www.docker.com/"><img alt="Docker ready" src="https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white"></a>
  <a href="./LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
  <a href="https://saverapi.net"><img alt="API: saverapi.net" src="https://img.shields.io/badge/API-saverapi.net-ff6a00"></a>
  <a href="https://github.com/saverapinet/saverapi-telegram-bot/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/saverapinet/saverapi-telegram-bot?style=social"></a>
</p>

<p align="center">
  🇬🇧 <a href="./docs/DOCS_EN.md"><b>English Docs</b></a>
  &nbsp;·&nbsp;
  🇺🇿 <a href="./docs/DOCS_UZ.md"><b>O'zbekcha Hujjatlar</b></a>
  &nbsp;·&nbsp;
  🔑 <a href="https://saverapi.net"><b>Get an API key</b></a>
</p>

---

## 🇬🇧 What is this?

**SaverAPI Bot** is a **production-ready, open-source Telegram media downloader bot** written in **Python 3.12** with **aiogram 3**, **PostgreSQL 16**, **Redis 7** and **Docker**.

It downloads **videos, photos, reels, stories, albums, music and audio** from **30+ social platforms** through a single, paid, rock-solid REST API — **[saverapi.net](https://saverapi.net)**.

> 💡 **Need a working API for your own downloader bot, SMM tool or saver website?**
> Get a key at **[saverapi.net](https://saverapi.net)** — YouTube, Instagram, TikTok, Twitter/X, Facebook + 25 more hostings, **one endpoint**, generous limits, friendly Telegram support.

## 🇺🇿 Bu nima?

**SaverAPI Bot** — **Python 3.12 + aiogram 3 + PostgreSQL + Redis + Docker** asosida yozilgan **ochiq manbali Telegram video/musiqa yuklab oluvchi bot**. **30+ ijtimoiy tarmoqdan** (YouTube, Instagram, TikTok, Twitter/X, Facebook, Pinterest, Reddit, VK, Likee, SoundCloud va boshqalardan) **bitta API kalit** orqali video, rasm, reel, story, album, musiqa va audio yuklab beradi.

> 💡 **O'zingizning yuklab oluvchi bot yoki SMM xizmatingiz uchun ishlovchi API kerakmi?** **[saverapi.net](https://saverapi.net)** dan kalit oling — bitta endpoint, yuqori limitlar, jonli Telegram qo'llab-quvvatlash.

---

## ✨ Features

- 🎬 **YouTube** — `144p / 240p / 360p / 480p / 720p / 1080p` video **+ MP3 audio**
- ⚡ **Instant YouTube delivery via Telegram `file_id`** — the API hands the bot a ready `file_id`, so nothing is downloaded to your server or re-uploaded; repeat requests are served from a Redis cache with **zero API calls**
- 📸 **Instagram** — post · reel · story · **album** (sent as a Telegram media group)
- 🎵 **TikTok**, **Twitter/X**, **Facebook**, **Pinterest**, **Likee**, **Reddit**, **Threads**, **Snapchat**, **VK**, **SoundCloud**, **Dailymotion**, **Twitch**, **LinkedIn**, **Tumblr**, **OK.ru**, **Bilibili**, **Rumble**, **Vimeo**, **9GAG**, **Kuaishou** …
- 🎶 `/top` — **Shazam country charts** (30+ countries, 10-per-page pagination, one-tap MP3 download)
- 🌐 **3 languages** out of the box: `uz` · `ru` · `en` (per-user via `/lang`)
- 📢 **Force-subscribe** to multiple channels (with Redis-cached status checks)
- 🛠 **Full admin panel** under `/admin`:
  - 📊 statistics (total / hour / day / week / month, active users, by hosting)
  - 👥 user management (paginated list, search, ban/unban, promote/demote admin)
  - 📢 force-subscribe channels (add / remove / toggle on the fly)
  - 📣 broadcasts — any message type (text, photo, video, audio, document, forward) with live progress and auto-deactivation of blockers
  - ⚙️ bot settings (toggle force-subscribe globally)
- ⚙️ **Local Bot API support** (`USE_LOCAL_API=true`) — upload files up to **2 GB**
- 🐘 **PostgreSQL 16** + SQLAlchemy 2.0 (async) + Alembic migrations
- 🔴 **Redis 7** for FSM, throttling, cache
- 🐳 **One-command Docker Compose** deploy
- 📈 **Anti-flood throttling** (atomic Redis SETNX-based)
- 🪵 Loguru with file rotation and separate error log
- 📦 Built on the official **[`saverapi-client`](https://pypi.org/project/saverapi-client/)** Python SDK ([source](https://github.com/saverapinet/saverapi-python))
- 🧪 **CI** on every push (byte-compile + unit tests + locale parity check)

---

## 🧩 One API. Every hosting.

This bot is a thin, beautiful client on top of **[saverapi.net](https://saverapi.net)**. You write **zero scraping logic**. You don't fight rotating Instagram bans, TikTok signatures or YouTube cipher updates — **the API does it for you**.

| Endpoint | Used for | Params |
|---|---|---|
| `GET /api/youtube-info-v2` | YouTube info + available formats | `url` |
| `GET /api/youtube-api` | YouTube direct download | `url`, `farmat` ∈ `1080\|720\|480\|360\|240\|144\|mp3` |
| `GET /api/youtube-telegram-base` | YouTube as a ready Telegram `file_id` for your bot | `url`, `farmat`, `bot_username` |
| `GET /api/all-in-one-downloader-api` | Universal (IG / TT / X / FB / …) | `url` |
| `GET /api/shazam-music-top` | Shazam country chart | `country` (e.g. `uz`, `us`, `ru`) |

All calls authenticated with `x-api-key`. **Grab a key on [saverapi.net](https://saverapi.net).**

The bot talks to the API through the official SDK — the same calls in your own code:

```python
from saverapi import AsyncSaverAPI          # pip install "saverapi-client[async]"

async with AsyncSaverAPI(api_key="YOUR_API_KEY") as api:
    res = await api.youtube_telegram("https://youtu.be/OORSiK8ScTI", "720", bot_username="@MyBot")
    await bot.send_video(chat_id, res["file_id"])   # no download, no re-upload
```

Node.js / TypeScript: [`npm install saverapi`](https://www.npmjs.com/package/saverapi).

### ⚡ How `file_id` delivery works

1. Set `BOT_USERNAME` in `.env` (and keep `YOUTUBE_FILE_ID=true`, the default).
2. On a YouTube request the bot asks the API for a `file_id` valid for **your** bot and sends it straight away.
3. The `file_id` is cached in Redis for 30 days — the next user asking for the same video and quality gets it instantly, without spending an API call.
4. If a `file_id` is not ready within `YOUTUBE_FILE_ID_WAIT` seconds (or the API returns an error), the bot falls back to the classic download-and-upload path automatically.

While the API delivers a file, your bot may receive media-only service messages; the bot ignores them. Set `YOUTUBE_FILE_ID=false` to always use the classic path.

---

## ⚡ Quick start (Docker)

```bash
git clone https://github.com/saverapinet/saverapi-telegram-bot.git
cd saverapi-telegram-bot
cp .env.example .env
# edit .env: BOT_TOKEN, SAVERAPI_KEY, ADMIN_IDS …
docker compose up -d --build
docker compose logs -f bot
```

That's it. Bot is online. 🎉

---

## 🐍 Quick start (local Python)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# make sure Postgres + Redis are running, then:
alembic upgrade head      # or it falls back to init_db()

python -m bot.main
```

---

## 📡 Local Bot API (2 GB files)

To bypass Telegram's 50 MB upload limit, run your own [`telegram-bot-api`](https://github.com/tdlib/telegram-bot-api) server and set in `.env`:

```env
USE_LOCAL_API=true
LOCAL_API_URL=http://127.0.0.1:8081
MAX_UPLOAD_SIZE=2147483648   # 2 GB
```

The bot auto-connects via `TelegramAPIServer.from_base(..., is_local=True)`.

---

## 🛡 Admin

- `/admin` — opens the panel (only for `ADMIN_IDS` or users with `is_admin=true` in DB)
- Add the bot as **admin** to any channel, then `/admin → 📢 Channels → ➕ Add` → send `@channel` or its `ID`
- Broadcast: `/admin → 📣 Broadcast` → send any message → confirm → watch live progress

---

## 📚 Documentation

Full deployment / customization / API docs are available in two languages:

- 🇬🇧 **English** — [docs/DOCS_EN.md](./docs/DOCS_EN.md)
- 🇺🇿 **O'zbekcha** — [docs/DOCS_UZ.md](./docs/DOCS_UZ.md)

---

## 🧱 Project layout

```text
botsss/
├── bot/
│   ├── handlers/         # user + admin handlers
│   ├── middlewares/      # db, user, i18n, throttling, subscription
│   ├── services/         # SaverAPI client, stream downloader, broadcaster
│   ├── database/         # models + repositories (async SQLAlchemy)
│   ├── keyboards/        # inline + reply
│   ├── locales/uz|ru|en/messages.json
│   ├── states/           # FSM
│   ├── utils/            # logger, redis, i18n, format
│   ├── config.py         # env-driven settings
│   ├── loader.py         # Bot + Dispatcher (cloud or local API)
│   └── main.py           # entry point
├── alembic/              # migrations
├── docs/                 # EN + UZ documentation
├── docker-compose.yml
├── Dockerfile
├── Makefile
└── .env.example
```

---

## 🌐 Add a new language

Copy `bot/locales/<code>/messages.json`, translate, and add the code to `SUPPORTED` in [bot/utils/i18n.py](bot/utils/i18n.py).

---

## ⭐ Why SaverAPI?

**[saverapi.net](https://saverapi.net)** is a **commercial-grade, single-key REST API** built specifically for downloader bots, SMM tools and saver websites:

- 🚀 **30+ social networks** under one roof
- 📈 99.9% uptime, geographically distributed
- 💳 Pay-as-you-go plans, custom enterprise quotas
- 💬 Real human support on Telegram
- 🔑 Free trial key — no credit card required

> 👉 **Start with a free trial key at [https://saverapi.net](https://saverapi.net).**

---

## 🤝 Contributing

PRs and issues welcome. Read [CONTRIBUTING.md](./CONTRIBUTING.md) first.

## 📄 License

[MIT](./LICENSE) © 2026 — free to use, fork, and rebrand. Just keep the SaverAPI attribution alive ❤️.

---

## 🔎 SEO / Keywords

> *For search engines & people looking for this — English + O'zbekcha:*

**English:**
`telegram bot` · `aiogram 3 example` · `aiogram 3 template` · `python telegram bot` · `python telegram downloader` · `open source telegram bot` ·
`youtube downloader bot` · `youtube to mp3 telegram bot` · `youtube to mp4 bot` · `youtube shorts downloader bot` ·
`instagram downloader bot` · `instagram reels downloader bot` · `instagram story saver telegram` · `instagram album downloader` ·
`tiktok downloader bot` · `tiktok no watermark bot` · `tiktok mp3 telegram` ·
`twitter video downloader bot` · `x video downloader bot` · `facebook video downloader bot` · `facebook reels downloader` ·
`pinterest downloader bot` · `pinterest video bot` · `reddit video downloader bot` · `snapchat downloader bot` · `likee downloader bot` ·
`vk video downloader bot` · `soundcloud downloader bot` · `twitch clip downloader bot` · `vimeo downloader bot` · `bilibili downloader bot` · `dailymotion downloader bot` ·
`shazam top chart bot` · `shazam music telegram bot` ·
`multi-language telegram bot` · `i18n aiogram` · `force subscribe telegram bot` · `mandatory subscription bot` ·
`telegram broadcast bot` · `mass message telegram bot` ·
`telegram bot postgres` · `telegram bot redis` · `telegram bot docker` · `local bot api telegram` · `telegram bot 2gb upload` ·
`saverapi` · `saverapi.net` · `saver api` · `social media saver api` · `all-in-one downloader api` · `social media downloader api` ·
`smm api` · `smm panel downloader` · `reseller downloader api` · `tiktok api alternative` · `instagram api alternative` · `youtube api alternative` ·
`free downloader api` · `paid downloader api` · `commercial downloader api`

**O'zbekcha:**
`telegram bot uzbekiston` · `o'zbek telegram bot` · `aiogram uzbek` ·
`video yuklovchi bot` · `mp3 yuklovchi bot` · `youtube yuklovchi bot` · `youtube mp3 bot uzbek` ·
`instagram saqlovchi bot` · `instagram yuklovchi bot` · `reels yuklovchi bot` · `story yuklovchi bot` ·
`tiktok yuklovchi bot` · `tiktok suvbelgisiz` · `tiktok mp3 yuklovchi` ·
`twitter video yuklovchi` · `facebook video yuklovchi` · `pinterest yuklovchi bot` · `reddit video yuklovchi` ·
`vk yuklovchi bot` · `likee yuklovchi bot` · `soundcloud yuklovchi` ·
`shazam top musiqa bot` · `oylik top musiqa bot` ·
`majburiy obuna bot` · `broadcast bot uzbek` · `reklama yuborish bot` ·
`postgres redis bot uzbek` · `docker telegram bot uzbek` ·
`saver bot uzbekistan` · `saverapi uzbek` · `saverapi.net uzbek` ·
`yuklovchi api` · `social media yuklovchi api` · `smm panel api uzbek` ·
`pulli api kalit` · `tijoriy api uzbek` · `bot uchun api uzbek`

---

<p align="center">
  Made with ❤️ by the <a href="https://saverapi.net">SaverAPI</a> team.<br/>
  <a href="https://saverapi.net">saverapi.net</a> · <a href="https://t.me/saverapi_news">Telegram channel</a>
</p>
