"""Tashqi URL'dan faylni serverga oqim bilan yuklab oluvchi servis."""
from __future__ import annotations

import asyncio
import os
import uuid
from pathlib import Path
from typing import AsyncIterator

import aiofiles
import aiohttp
from loguru import logger

from bot.config import settings


CHUNK_SIZE = 1024 * 256  # 256 KB


class StreamDownloader:
    def __init__(self) -> None:
        self._session: aiohttp.ClientSession | None = None
        self._lock = asyncio.Lock()
        self.download_dir: Path = settings.download_path

    async def session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            async with self._lock:
                if self._session is None or self._session.closed:
                    timeout = aiohttp.ClientTimeout(total=600, connect=20)
                    self._session = aiohttp.ClientSession(
                        timeout=timeout,
                        headers={"User-Agent": "Mozilla/5.0 (compatible; SaverBot/1.0)"},
                    )
        return self._session

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    async def head_size(self, url: str) -> int | None:
        sess = await self.session()
        try:
            async with sess.head(url, allow_redirects=True) as r:
                size = r.headers.get("Content-Length")
                return int(size) if size and size.isdigit() else None
        except Exception:  # noqa: BLE001
            return None

    async def download(self, url: str, filename: str | None = None, max_size: int | None = None) -> Path:
        """URL'ni serverga yuklab beradi va lokal yo'lni qaytaradi."""
        sess = await self.session()
        ext = _safe_ext(filename) or _guess_ext(url) or ".bin"
        out_name = f"{uuid.uuid4().hex}{ext}"
        out_path = self.download_dir / out_name
        bytes_written = 0
        try:
            async with sess.get(url) as resp:
                if resp.status >= 400:
                    raise RuntimeError(f"HTTP {resp.status} while fetching media")
                content_len = resp.headers.get("Content-Length")
                if max_size and content_len and content_len.isdigit():
                    if int(content_len) > max_size:
                        raise OverflowError(int(content_len))
                async with aiofiles.open(out_path, "wb") as f:
                    async for chunk in resp.content.iter_chunked(CHUNK_SIZE):
                        bytes_written += len(chunk)
                        if max_size and bytes_written > max_size:
                            raise OverflowError(bytes_written)
                        await f.write(chunk)
            return out_path
        except Exception:
            if out_path.exists():
                try:
                    out_path.unlink()
                except OSError:
                    pass
            raise

    @staticmethod
    def cleanup(path: Path | None) -> None:
        if not path:
            return
        try:
            if path.exists():
                path.unlink()
        except OSError as e:  # noqa: BLE001
            logger.warning("Cleanup failed for {}: {}", path, e)


def _safe_ext(name: str | None) -> str | None:
    if not name:
        return None
    _, ext = os.path.splitext(name)
    return ext if ext and len(ext) <= 6 else None


def _guess_ext(url: str) -> str | None:
    url = url.split("?")[0]
    for e in (".mp4", ".mp3", ".m4a", ".webm", ".jpg", ".jpeg", ".png", ".gif", ".webp"):
        if url.lower().endswith(e):
            return e
    return None


async def stream_bytes(url: str, max_size: int | None = None) -> AsyncIterator[bytes]:
    """Generator: bayt-bayt oqim. Album rasmlarini diskka yozmasdan yuborish uchun."""
    sess = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=300))
    try:
        async with sess.get(url) as resp:
            resp.raise_for_status()
            total = 0
            async for chunk in resp.content.iter_chunked(CHUNK_SIZE):
                total += len(chunk)
                if max_size and total > max_size:
                    raise OverflowError(total)
                yield chunk
    finally:
        await sess.close()
