# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] — 2026-05-27

### Added

- Initial public release.
- 30+ social-media hostings via [saverapi.net](https://saverapi.net):
  YouTube, Instagram, TikTok, Twitter/X, Facebook, Pinterest, Likee,
  Reddit, Threads, Snapchat, VK, SoundCloud, Dailymotion, Twitch,
  LinkedIn, Tumblr, OK.ru, Bilibili, Rumble, Vimeo, 9GAG, Kuaishou …
- YouTube format picker (144p–1080p, MP3).
- Instagram album → Telegram media group.
- `/top` — Shazam country charts (30+ countries, paginated, 1-tap MP3).
- 3 languages: `uz`, `ru`, `en`.
- Force-subscribe to multiple channels.
- Admin panel: stats, users, channels, broadcast, settings.
- Broadcast with live progress + auto-deactivate blockers.
- Anti-flood throttling via Redis SET NX.
- Local Bot API support (2 GB uploads).
- Async SQLAlchemy 2.0 + Alembic migrations.
- One-command Docker Compose deploy.
