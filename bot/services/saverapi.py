"""saverapi.net klienti — rasmiy `saverapi-client` SDK ustidagi yupqa qatlam.

SDK: https://pypi.org/project/saverapi-client/ (qayta urinish, xato sinflari va
timeout'lar shu yerda hal qilinadi).
"""
from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger
from saverapi import AsyncSaverAPI, SaverAPIError

from bot.config import settings

__all__ = ["SaverAPI", "SaverAPIError", "TELEGRAM_FORMATS", "api_root", "normalize_bot_username"]

#: `/youtube-telegram-base` qabul qiladigan formatlar.
TELEGRAM_FORMATS = frozenset({"1080", "720", "480", "360", "240", "144", "mp3"})


def api_root(base_url: str) -> str:
    """`https://saverapi.net` -> `https://saverapi.net/api` (ikkalasi ham qabul qilinadi)."""
    base = base_url.rstrip("/")
    return base if base.endswith("/api") else f"{base}/api"


def normalize_bot_username(username: str) -> str:
    """`mybot` / `@mybot` -> `@mybot`; bo'sh bo'lsa bo'sh qaytadi."""
    name = (username or "").strip().lstrip("@")
    return f"@{name}" if name else ""


class SaverAPI:
    """Bot uchun kerakli endpointlar.

    • youtube_info      — /youtube-info-v2
    • youtube_download  — /youtube-api (1080|720|480|360|240|144|mp3)
    • youtube_file_id   — /youtube-telegram-base: bot uchun tayyor Telegram file_id
    • universal         — /all-in-one-downloader-api (Instagram, TikTok, X, FB …)
    • shazam_top        — /shazam-music-top
    """

    def __init__(self, base_url: str | None = None, api_key: str | None = None, client: Any = None) -> None:
        self._client = client or AsyncSaverAPI(
            api_key=api_key or settings.saverapi_key,
            base_url=api_root(base_url or settings.saverapi_base_url),
            timeout=120,
            max_retries=2,
        )

    async def close(self) -> None:
        await self._client.aclose()

    # ---------------- YouTube ----------------

    async def youtube_info(self, url: str) -> dict[str, Any]:
        return await self._client.youtube_info(url)

    async def youtube_download(self, url: str, fmt: str) -> dict[str, Any]:
        """fmt: 1080|720|480|360|240|144|mp3."""
        return await self._client.youtube(url, fmt)

    async def youtube_file_id(
        self,
        url: str,
        fmt: str,
        bot_username: str,
        max_wait: float = 120,
    ) -> dict[str, Any] | None:
        """Shu bot uchun tayyor Telegram `file_id` ni oladi.

        Javob `status=processing` bo'lsa, `retry_after` soniyadan keyin qayta
        so'raydi — jami `max_wait` soniyagacha. `file_id` kelmasa (xato, vaqt
        tugadi, format qo'llanmaydi) `None` qaytaradi: chaqiruvchi oddiy
        yuklab-qayta-yuklash yo'liga o'tadi.
        """
        bot_username = normalize_bot_username(bot_username)
        if not bot_username or fmt not in TELEGRAM_FORMATS:
            return None

        loop = asyncio.get_running_loop()
        deadline = loop.time() + max_wait
        while True:
            try:
                data = await self._client.youtube_telegram(url, fmt, bot_username)
            except SaverAPIError as e:
                logger.warning("youtube_telegram failed ({}): {}", getattr(e, "status_code", "?"), e)
                return None

            if data.get("file_id"):
                return data
            if data.get("status") != "processing":
                logger.warning("youtube_telegram: no file_id in response (status={})", data.get("status"))
                return None

            try:
                delay = max(1.0, float(data.get("retry_after") or 5))
            except (TypeError, ValueError):
                delay = 5.0
            if loop.time() + delay > deadline:
                logger.info("youtube_telegram: still processing after {}s, falling back", max_wait)
                return None
            await asyncio.sleep(delay)

    # ---------------- Universal ----------------

    async def universal(self, url: str) -> dict[str, Any]:
        """TikTok, Instagram, Twitter/X, Facebook, va boshqalar."""
        return await self._client.download(url)

    # ---------------- Shazam ----------------

    async def shazam_top(self, country: str = "us") -> dict[str, Any]:
        return await self._client.shazam_top(country)
