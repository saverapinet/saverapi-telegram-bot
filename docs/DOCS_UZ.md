# 📘 SaverAPI Telegram Bot — To'liq qo'llanma (O'zbekcha)

> Python (aiogram 3) asosida yozilgan eng to'liq, **ochiq manbali ijtimoiy tarmoq video yuklab oluvchi Telegram bot** — quvvati [**saverapi.net**](https://saverapi.net) API'sidan.
>
> **YouTube, Instagram, TikTok, Twitter/X, Facebook, Pinterest, Reddit, Snapchat, VK, Likee, SoundCloud, Twitch, Vimeo** va yana **20+** ijtimoiy tarmoqdan video, foto, reel, story, album, musiqa yuklab beradi. Shu bilan birga **Shazam mamlakat top chartlari** ham qo'llab-quvvatlanadi. PostgreSQL + Redis + Docker, to'liq admin panel, 3 til, majburiy obuna, ommaviy xabar yuborish (broadcast).

---

## Mundarija

- [1. Arxitektura](#1-arxitektura)
- [2. Talablar](#2-talablar)
- [3. O'rnatish](#3-ornatish)
- [4. Sozlash (`.env`)](#4-sozlash-env)
- [5. Docker bilan ishga tushirish](#5-docker-bilan-ishga-tushirish)
- [6. Docker'siz ishga tushirish](#6-dockersiz-ishga-tushirish)
- [7. Bazani yangilash (Alembic)](#7-bazani-yangilash-alembic)
- [8. Local Bot API (2 GB fayllar)](#8-local-bot-api-2-gb-fayllar)
- [9. Admin panel](#9-admin-panel)
- [10. Majburiy obuna](#10-majburiy-obuna)
- [11. Broadcast (ommaviy xabar)](#11-broadcast-ommaviy-xabar)
- [12. Ko'p tillik](#12-kop-tillik)
- [13. SaverAPI endpoint'lari](#13-saverapi-endpointlari)
- [14. Tez-tez beriladigan savollar](#14-tez-tez-beriladigan-savollar)
- [15. Nega SaverAPI?](#15-nega-saverapi)

---

## 1. Arxitektura

```text
Telegram ──► aiogram Dispatcher ──► Middleware'lar ──► Router'lar
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            │                          │                          │
        PostgreSQL                   Redis                    saverapi.net
        (foydalanuvchilar,         (FSM, throttling,         (universal
         loglar, yuklab            obuna kesh,                downloader,
         olishlar, kanallar)       top-chart kesh)            YouTube, Shazam)
```

Middleware'lar **shu tartibda** ishlaydi:

1. **DbSessionMiddleware** — har bir update uchun yangi async SQLAlchemy sessiya
2. **UserMiddleware** — Telegram user'ni DB'ga yozadi, `user / lang / is_admin` ni handler'larga uzatadi
3. **I18nMiddleware** — foydalanuvchi tilida tarjima funksiyasini qo'shadi
4. **ThrottlingMiddleware** — Redis NX bilan atomar anti-flood (default `0.7 sek`)
5. **SubscriptionMiddleware** — majburiy obuna kanallarini tekshiradi (Redis cache)

---

## 2. Talablar

- Python **3.12+**
- PostgreSQL **14+** (16 tavsiya etiladi)
- Redis **6+** (7 tavsiya etiladi)
- Docker va Docker Compose (tavsiya etiladi) — *yoki* tabiiy o'rnatish
- Telegram **Bot Token** — [@BotFather](https://t.me/BotFather)dan oling
- **SaverAPI kalit** — [https://saverapi.net](https://saverapi.net) saytidan oling

---

## 3. O'rnatish

```bash
git clone https://github.com/saverapinet/saverapi-telegram-bot.git
cd saverapi-telegram-bot
cp .env.example .env
```

`.env` faylini ochib, quyidagi bo'limdagi maydonlarni to'ldiring.

---

## 4. Sozlash (`.env`)

| Kalit | Majburiy | Tavsif |
|---|---|---|
| `BOT_TOKEN` | ✅ | BotFather bergan token |
| `BOT_USERNAME` | ◯ | `@` siz. Caption'da "via @sizning_bot" sifatida ishlatiladi; `file_id` rejimi uchun shart |
| `USE_LOCAL_API` | ◯ | Local Bot API'ni yoqish uchun `true` (2 GB) |
| `LOCAL_API_URL` | ◯ | Masalan, `http://127.0.0.1:8081` |
| `LOCAL_API_FILES_DIR` | ◯ | Local API fayllarni saqlovchi katalog |
| `ADMIN_IDS` | ✅ | Birinchi adminlar Telegram ID'lari, vergul bilan |
| `SAVERAPI_BASE_URL` | ◯ | Default `https://saverapi.net` |
| `SAVERAPI_KEY` | ✅ | saverapi.net'dan olingan kalit |
| `YOUTUBE_FILE_ID` | ◯ | `true` (standart): YouTube tayyor Telegram `file_id` orqali yuboriladi — yuklash/qayta yuklash yo'q. `BOT_USERNAME` kerak. `false`: eski usul |
| `YOUTUBE_FILE_ID_WAIT` | ◯ | `file_id` ni necha soniya kutish, keyin eski usulga o'tadi (standart `120`) |
| `POSTGRES_*` | ✅ | DB ulanishi |
| `REDIS_*` | ✅ | Redis ulanishi |
| `DEFAULT_LANGUAGE` | ◯ | `uz` / `ru` / `en` (default `uz`) |
| `DOWNLOAD_DIR` | ◯ | Vaqtinchalik fayllar uchun katalog |
| `LOG_LEVEL` | ◯ | `INFO` / `DEBUG` / `WARNING` |
| `MAX_UPLOAD_SIZE` | ◯ | Bytes. Cloud=`52428800`, Local API=`2147483648` |

---

## 5. Docker bilan ishga tushirish

```bash
docker compose up -d --build
docker compose logs -f bot
```

Uchta konteyner ko'tariladi: `postgres`, `redis`, `bot`. Tarmoq Compose tomonidan avtomatik sozlanadi.

To'xtatish:

```bash
docker compose down
```

Kodni yangilagandan keyin qayta yig'ish:

```bash
docker compose up -d --build
```

---

## 6. Docker'siz ishga tushirish

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Postgres va Redis ishlayotganini tekshiring.
alembic upgrade head      # migratsiyalarni qo'llang

python -m bot.main
```

To'xtatish uchun **Ctrl+C** bosing. Bot `SIGINT/SIGTERM` signallarini ushlaydi va resurslarni xavfsiz yopadi (DB, HTTP sessiya, Redis).

---

## 7. Bazani yangilash (Alembic)

```bash
# Model o'zgargandan keyin yangi migratsiya yarating:
alembic revision --autogenerate -m "izoh"

# Migratsiyalarni qo'llang:
alembic upgrade head

# Bittaga orqaga qaytarish:
alembic downgrade -1
```

Birinchi ishga tushganda Alembic versiyasi bo'lmasa, bot `init_db()` orqali jadval yaratish bilan zaxira ishni bajaradi.

---

## 8. Local Bot API (2 GB fayllar)

Cloud Bot API faylni **50 MB** dan yuqori yubora olmaydi. **2 GB** gacha qo'llab-quvvatlash uchun o'z serverni ko'taring:

```bash
git clone --recursive https://github.com/tdlib/telegram-bot-api.git
cd telegram-bot-api
# upstream qurish yo'riqnomasiga rioya qiling
./telegram-bot-api --local --api-id=...  --api-hash=...
```

So'ng `.env`'da:

```env
USE_LOCAL_API=true
LOCAL_API_URL=http://127.0.0.1:8081
MAX_UPLOAD_SIZE=2147483648
```

Bot avtomatik shu serverga ulanadi.

---

## 9. Admin panel

**`/admin`** ni `ADMIN_IDS` ro'yxatidagi yoki DB'da `is_admin=true` bo'lgan foydalanuvchi yuborsa, admin panel ochiladi.

Bo'limlar:

- 📊 **Statistika** — foydalanuvchilar (jami / soat / kun / hafta / oy / faollik), yuklab olishlar, eng faol hosting'lar (30 kun)
- 👥 **Foydalanuvchilar** — pagination, qidiruv (ID/username/ism), ban/unban, admin tayinlash/olib tashlash
- 📢 **Majburiy kanallar** — qo'shish/o'chirish, yoqib/o'chirib qo'yish
- 📣 **Broadcast** — barcha aktiv foydalanuvchilarga istalgan turdagi xabar yuborish
- ⚙️ **Sozlamalar** — majburiy obunani global yoqib/o'chirib qo'yish

---

## 10. Majburiy obuna

1. Botingizni kerakli kanalga **admin** sifatida qo'shing.
2. `/admin → 📢 Majburiy kanallar → ➕ Qo'shish`
3. `@kanal` yoki `-100…` ID yuboring.
4. Bot kanalda admin huquqi borligini tekshirib, invite link yaratadi va saqlaydi.
5. Shundan keyin admin bo'lmagan har bir foydalanuvchi *aktiv* kanallarning hammasiga obuna bo'lishi shart. Holat Redis'da 60 sekund cache'lanadi (`subs:ok:{user_id}`).

Majburiy obunani vaqtinchalik o'chirish uchun: `/admin → ⚙️ Sozlamalar`.

---

## 11. Broadcast (ommaviy xabar)

- `/admin → 📣 Xabar yuborish` → istalgan turdagi xabarni yuboring — matn, foto, video, audio, hujjat yoki forward.
- Tasdiq oynasida nechta foydalanuvchiga yuborilishi ko'rsatiladi.
- ✅ Tasdiqlagandan keyin bot `copy_message` orqali yuboradi (anonimligini saqlab) va jonli progress chiqaradi.
- Botni bloklab qo'ygan foydalanuvchilar **avtomatik `is_active=false`** bo'ladi va keyingi broadcast'larda chetlab o'tiladi.

Anti-flood bilan ~30 xabar/sek tezlikda yuboriladi, `RetryAfter` xatosi avtomatik kutiladi.

---

## 12. Ko'p tillik

Boshlang'ich tillar: `uz` · `ru` · `en`. Foydalanuvchilar `/lang` orqali almashtiradi.

Yangi til qo'shish, masalan `kk`:

1. `bot/locales/uz/messages.json` ni `bot/locales/kk/messages.json` ga nusxalang.
2. Kalitlarni saqlab, qiymatlarni tarjima qiling.
3. [bot/utils/i18n.py](../bot/utils/i18n.py) ichidagi `SUPPORTED` ga `"kk"` ni qo'shing.
4. [bot/keyboards/inline.py](../bot/keyboards/inline.py) ichidagi `language_kb()` ga tugma qo'shing.
5. [bot/database/models.py](../bot/database/models.py) ichidagi `Language` enum'ga qo'shib, yangi migratsiya yarating.

---

## 13. SaverAPI endpoint'lari

Barcha endpoint'lar `x-api-key: <SAVERAPI_KEY>` header bilan chaqiriladi.

### YouTube ma'lumotlari

```http
GET /api/youtube-info-v2?url=https://youtu.be/dQw4w9WgXcQ
```

Meta-ma'lumot + mavjud `formats` (`144p`–`1080p` + `mp3`).

### YouTube yuklash

```http
GET /api/youtube-api?url=...&farmat=720
```

`farmat` ∈ `1080 | 720 | 480 | 360 | 240 | 144 | mp3` → to'g'ridan-to'g'ri CDN URL qaytaradi.

### Universal downloader

```http
GET /api/all-in-one-downloader-api?url=https://www.instagram.com/p/...
```

**Instagram, TikTok, Twitter/X, Facebook, Pinterest, Reddit, Snapchat, VK, Likee, SoundCloud, Threads, Twitch, LinkedIn, Tumblr, OK.ru, Bilibili, Rumble, Vimeo, 9GAG, Kuaishou** va boshqalar uchun.

Qaytaradi: `type` (`video|image|audio|album`), `download_url`, album uchun `medias[]`, `caption`, `thumb`.

### Shazam top

```http
GET /api/shazam-music-top?country=us
```

Mamlakat kodi ISO-3166 alpha-2 (`uz`, `us`, `ru`, `tr`, …). Top 100 chartni qaytaradi.

> 🔑 **Kalitni shu yerdan oling: [saverapi.net](https://saverapi.net).**

---

## 14. Tez-tez beriladigan savollar

**Bot javob bermayapti.** `docker compose logs -f bot` ni tekshiring. `BOT_TOKEN` to'g'rimi va bot boshqa joyda parallel polling qilmayotganini tekshiring (Telegram bir vaqtda faqat bitta polling sessionga ruxsat beradi).

**`Forbidden: bot is not a member of the channel`.** Majburiy obuna kanalida bot albatta **administrator** bo'lishi kerak (oddiy a'zo emas).

**Fayl juda katta.** **Local Bot API** ga o'ting (§8), `MAX_UPLOAD_SIZE`ni `2147483648` qiling.

**`SaverAPIError 401/403`.** `SAVERAPI_KEY` noto'g'ri yoki tugagan. [saverapi.net](https://saverapi.net)ga tashrif buyuring.

**Postgres ulanmayapti.** Docker Compose'da host nomi `postgres` (emas `localhost`). `bot` konteyneri ichida `POSTGRES_HOST=postgres` bo'lishi kerak.

**`Target database is not up to date`.** Yangi migratsiyadan keyin `alembic upgrade head` ni ishga tushuring.

---

## 15. Nega SaverAPI?

- Bitta kalit — **30+ hosting**.
- Scraping yo'q, captcha yo'q, proxy almashtirish yo'q.
- Yuqori parallel ishlash, geografik dublikat.
- Pay-as-you-go va korxona tariflari.
- **Telegram** orqali jonli qo'llab-quvvatlash.

➡️ **Hozir boshlang: [https://saverapi.net](https://saverapi.net)**

---

## Ilova — Qidiruv kalit so'zlari (SEO)

> *Bu loyihani va biz yetkazib beradigan API'ni odamlar shu nomlar bilan qidirishadi. Topib olishi oson bo'lsin uchun shu yerga indekslab qo'yamiz.*

**Telegram bot texnologiyalari:** `telegram bot uzbekistan`, `o'zbek telegram bot`, `aiogram uzbek qollanma`, `aiogram 3 misol`, `python telegram bot uzbek`, `ochiq manbali telegram bot`, `production telegram bot`, `telegram bot postgres redis`, `telegram bot docker uzbek`, `2gb fayl yuklovchi bot`, `local bot api telegram uzbek`.

**Yuklab oluvchi botlar:** `ijtimoiy tarmoq yuklovchi bot`, `video yuklovchi bot`, `mp3 yuklovchi bot`, `audio yuklovchi bot`, `media saqlovchi bot`, `youtube yuklovchi bot`, `youtube mp3 yuklovchi bot uzbek`, `youtube shorts yuklovchi bot`, `instagram yuklovchi bot uzbek`, `instagram reels yuklovchi`, `instagram story saqlovchi`, `instagram album yuklovchi`, `tiktok yuklovchi bot uzbek`, `tiktok suvbelgisiz`, `tiktok mp3 yuklovchi`, `twitter video yuklovchi`, `x.com video yuklovchi`, `facebook video yuklovchi`, `facebook reels yuklovchi`, `pinterest video bot`, `reddit video yuklovchi`, `snapchat yuklovchi bot`, `likee yuklovchi bot`, `vk video yuklovchi`, `soundcloud yuklovchi`, `twitch klip yuklovchi`, `vimeo yuklovchi`, `bilibili yuklovchi`, `dailymotion yuklovchi`, `9gag yuklovchi`, `linkedin video yuklovchi`, `tumblr yuklovchi`, `ok.ru yuklovchi`, `rumble yuklovchi`, `threads video yuklovchi`, `shazam top musiqa bot`.

**Bot funksiyalari:** `majburiy obuna bot uzbek`, `kanalga obuna majburiy`, `broadcast bot uzbek`, `ommaviy xabar bot`, `admin panel telegram bot`, `i18n aiogram uzbek`, `ko'p tilli telegram bot`, `sqlalchemy 2 async uzbek`, `alembic async uzbek`, `redis fsm aiogram`, `anti-flood telegram bot`.

**API kalit so'zlar:** `saverapi`, `saverapi.net`, `saver api uzbek`, `yuklovchi api uzbek`, `ijtimoiy tarmoq yuklovchi api`, `tijoriy yuklovchi api`, `pulli yuklovchi api uzbek`, `tiktok api uzbek`, `instagram api uzbek`, `youtube api uzbek`, `smm panel api uzbek`, `smm api kalit`, `reseller yuklovchi api`, `media api uzbek`, `multi-platform yuklovchi api`.
