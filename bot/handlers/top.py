"""/top — Shazam mamlakat top chartlari + 10 talab pagination + MP3 yuklash."""
from __future__ import annotations

import json

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, FSInputFile, Message
from loguru import logger
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.database.models import DownloadStatus, User
from bot.database.repositories import DownloadRepository
from bot.keyboards.inline import top_countries_kb, top_list_kb
from bot.services.downloader import StreamDownloader
from bot.services.saverapi import SaverAPI, SaverAPIError
from bot.utils.format import human_size, safe_html, truncate
from bot.utils.i18n import i18n


router = Router(name="top")

PAGE_SIZE = 10
CACHE_TTL = 60 * 30  # 30 daqiqa


def _cache_key(country: str) -> str:
    return f"shazam:top:{country}"


async def _fetch_top(saverapi: SaverAPI, redis: Redis, country: str) -> dict | None:
    key = _cache_key(country)
    cached = await redis.get(key)
    if cached:
        try:
            return json.loads(cached)
        except Exception:  # noqa: BLE001
            pass
    try:
        data = await saverapi.shazam_top(country=country)
    except SaverAPIError as e:
        logger.warning("shazam_top failed: {}", e)
        return None
    if not data or data.get("status") != "success":
        return None
    await redis.set(key, json.dumps(data), ex=CACHE_TTL)
    return data


def _country_label(data: dict) -> str:
    return data.get("country") or data.get("country_code") or "?"


def _format_page(data: dict, page: int, lang: str) -> tuple[str, list[tuple[int, str]], int]:
    songs = data.get("songs") or []
    total_pages = max(1, (len(songs) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(1, min(page, total_pages))
    start = (page - 1) * PAGE_SIZE
    chunk = songs[start : start + PAGE_SIZE]

    title = i18n.t(lang, "top.title", country=safe_html(_country_label(data)))
    lines = [title, ""]
    rows: list[tuple[int, str]] = []
    for s in chunk:
        pos = int(s.get("position") or 0)
        t = (s.get("title") or "").strip().strip("\\")
        a = (s.get("artist") or "").strip().strip("\\")
        lines.append(i18n.t(lang, "top.song_row", pos=pos, title=safe_html(truncate(t, 80)), artist=safe_html(truncate(a, 60))))
        rows.append((pos, f"{t} - {a}"))
    return "\n".join(lines), rows, total_pages


@router.message(Command("top"))
async def cmd_top(message: Message, lang: str, **_) -> None:
    await message.answer(i18n.t(lang, "top.choose_country"), reply_markup=top_countries_kb())


@router.callback_query(F.data == "top:countries")
async def cb_countries(call: CallbackQuery, lang: str, **_) -> None:
    try:
        await call.message.edit_text(i18n.t(lang, "top.choose_country"), reply_markup=top_countries_kb())
    except Exception:  # noqa: BLE001
        await call.message.answer(i18n.t(lang, "top.choose_country"), reply_markup=top_countries_kb())
    await call.answer()


@router.callback_query(F.data.startswith("top:c:"))
async def cb_country(call: CallbackQuery, lang: str, saverapi: SaverAPI, redis: Redis, **_) -> None:
    try:
        _, _, country, page_s = call.data.split(":", 3)
        page = int(page_s)
    except ValueError:
        await call.answer()
        return

    await call.answer()
    data = await _fetch_top(saverapi, redis, country)
    if data is None:
        await call.message.answer(i18n.t(lang, "downloader.api_error"))
        return
    text, rows, total = _format_page(data, page, lang)
    kb = top_list_kb(country, page, total, rows, lang)
    try:
        await call.message.edit_text(text, reply_markup=kb)
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("top:p:"))
async def cb_pick(
    call: CallbackQuery,
    user: User,
    lang: str,
    saverapi: SaverAPI,
    redis: Redis,
    downloader: StreamDownloader,
    session: AsyncSession,
    **_,
) -> None:
    try:
        _, _, country, pos_s, _page = call.data.split(":", 4)
        pos = int(pos_s)
    except ValueError:
        await call.answer()
        return

    data = await _fetch_top(saverapi, redis, country)
    if data is None:
        await call.answer(i18n.t(lang, "downloader.api_error"), show_alert=True)
        return
    songs = data.get("songs") or []
    target = next((s for s in songs if int(s.get("position") or -1) == pos), None)
    if not target:
        await call.answer(i18n.t(lang, "common.not_found"), show_alert=True)
        return

    await call.answer(i18n.t(lang, "top.searching_youtube"))
    title = (target.get("title") or "").strip().strip("\\")
    artist = (target.get("artist") or "").strip().strip("\\")
    query = f"{artist} - {title}".strip(" -")

    # YouTube'da qidirish — saverapi shu qidiruvni qabul qiladi
    yt_url = f"https://music.youtube.com/search?q={query}"
    notice = await call.message.answer(i18n.t(lang, "downloader.downloading"))
    dl_repo = DownloadRepository(session)
    file_path = None
    try:
        # avval info olib ko'ramiz; agar topilmasa to'g'ridan-to'g'ri url orqali urinamiz
        try:
            await saverapi.youtube_info(yt_url)
        except SaverAPIError:
            pass

        try:
            res = await saverapi.youtube_download(yt_url, fmt="mp3")
        except SaverAPIError as e:
            await notice.edit_text(i18n.t(lang, "top.not_found_yt"))
            await dl_repo.log(user.id, "shazam-top", yt_url, media_type="audio", quality="mp3", status=DownloadStatus.FAILED, error=str(e)[:255])
            return

        dl_url = res.get("url") or res.get("download_url")
        if not dl_url:
            await notice.edit_text(i18n.t(lang, "top.not_found_yt"))
            return

        head = await downloader.head_size(dl_url)
        if head and head > settings.max_upload_size:
            await notice.edit_text(i18n.t(lang, "downloader.too_large", size=human_size(head)))
            return

        try:
            file_path = await downloader.download(dl_url, filename=f"{query[:60]}.mp3", max_size=settings.max_upload_size)
        except OverflowError as ov:
            await notice.edit_text(i18n.t(lang, "downloader.too_large", size=human_size(int(ov.args[0] or 0))))
            return

        await notice.edit_text(i18n.t(lang, "downloader.uploading"))
        await call.message.answer_audio(
            audio=FSInputFile(file_path, filename=f"{query[:60]}.mp3"),
            title=truncate(title, 60),
            performer=truncate(artist, 60),
            caption=f"🎧 <b>{safe_html(title)}</b>\n👤 {safe_html(artist)}",
        )
        try:
            await notice.delete()
        except Exception:  # noqa: BLE001
            pass

        await dl_repo.log(
            user.id,
            hosting="shazam-top",
            url=yt_url,
            media_type="audio",
            quality="mp3",
            file_size=file_path.stat().st_size if file_path else None,
            status=DownloadStatus.SUCCESS,
        )
    except Exception as e:  # noqa: BLE001
        logger.exception("top pick error: {}", e)
        try:
            await notice.edit_text(i18n.t(lang, "common.error"))
        except Exception:  # noqa: BLE001
            pass
    finally:
        StreamDownloader.cleanup(file_path)
