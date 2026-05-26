"""saverapi.net uchun async klient."""
from __future__ import annotations

import asyncio
from typing import Any

import aiohttp
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from bot.config import settings


class SaverAPIError(Exception):
    pass


class SaverAPI:
    """Singleton uslubidagi yengil klient.

    Endpointlar:
      • /api/youtube-info-v2?url=...
      • /api/youtube-api?url=...&farmat=720|480|360|240|144|mp3|1080
      • /api/all-in-one-downloader-api?url=... — Instagram, TikTok, X, FB va boshqalar
      • /api/shazam-music-top?country=us
    """

    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        self.base_url = (base_url or settings.saverapi_base_url).rstrip("/")
        self.api_key = api_key or settings.saverapi_key
        self._session: aiohttp.ClientSession | None = None
        self._lock = asyncio.Lock()

    async def session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            async with self._lock:
                if self._session is None or self._session.closed:
                    timeout = aiohttp.ClientTimeout(total=120, connect=15)
                    self._session = aiohttp.ClientSession(
                        timeout=timeout,
                        headers={
                            "x-api-key": self.api_key,
                            "Content-Type": "application/json",
                            "User-Agent": "SaverBot/1.0 (+aiogram)",
                        },
                    )
        return self._session

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    @retry(
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=6),
        reraise=True,
    )
    async def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        sess = await self.session()
        url = f"{self.base_url}{path}"
        logger.debug("GET {} {}", url, params)
        async with sess.get(url, params=params) as resp:
            try:
                data = await resp.json(content_type=None)
            except Exception as exc:  # noqa: BLE001
                raise SaverAPIError(f"Invalid JSON from API ({resp.status})") from exc
            if resp.status >= 500:
                raise aiohttp.ClientResponseError(
                    request_info=resp.request_info,
                    history=resp.history,
                    status=resp.status,
                    message=str(data)[:200],
                )
            if resp.status >= 400:
                raise SaverAPIError(f"API {resp.status}: {data}")
            return data

    # ---------------- YouTube ----------------

    async def youtube_info(self, url: str) -> dict[str, Any]:
        return await self._get("/api/youtube-info-v2", {"url": url})

    async def youtube_download(self, url: str, fmt: str) -> dict[str, Any]:
        """fmt: 1080|720|480|360|240|144|mp3."""
        return await self._get("/api/youtube-api", {"url": url, "farmat": fmt})

    # ---------------- Universal ----------------

    async def universal(self, url: str) -> dict[str, Any]:
        """TikTok, Instagram, Twitter/X, Facebook, va boshqalar."""
        return await self._get("/api/all-in-one-downloader-api", {"url": url})

    # ---------------- Shazam ----------------

    async def shazam_top(self, country: str = "us") -> dict[str, Any]:
        return await self._get("/api/shazam-music-top", {"country": country})
