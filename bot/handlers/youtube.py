"""YouTube havolasini qayta ishlash: info ko'rsatish + format tugmalari + yuklash."""
from __future__ import annotations

import re
from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, FSInputFile, Message
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.database.models import DownloadStatus, User
from bot.database.repositories import DownloadRepository
from bot.filters.url import UrlFilter
from bot.keyboards.inline import youtube_formats_kb
from bot.services.downloader import StreamDownloader
from bot.services.saverapi import SaverAPI, SaverAPIError
from bot.utils.format import human_size, safe_html, truncate
from bot.utils.i18n import i18n


router = Router(name="youtube")


VIDEO_ID_RE = re.compile(
    r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})"
)


def _extract_video_id(url: str) -> str | None:
    m = VIDEO_ID_RE.search(url)
    return m.group(1) if m else None


def _format_duration(seconds: int | None) -> str:
    if not seconds:
        return "—"
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


@router.message(UrlFilter(only=("youtube",)))
async def maybe_youtube(message: Message, url: str, hosting: str, lang: str, saverapi: SaverAPI, **_) -> None:
    progress = await message.answer(i18n.t(lang, "downloader.processing"))
    try:
        info = await saverapi.youtube_info(url)
    except SaverAPIError as e:
        logger.warning("youtube_info failed: {}", e)
        await progress.edit_text(i18n.t(lang, "downloader.api_error"))
        return
    except Exception as e:  # noqa: BLE001
        logger.exception("youtube_info exception: {}", e)
        await progress.edit_text(i18n.t(lang, "common.error"))
        return

    if not info or not info.get("ok"):
        await progress.edit_text(i18n.t(lang, "downloader.unsupported"))
        return

    video_id = info.get("video_id") or _extract_video_id(url) or url
    title = info.get("title") or "—"
    author = info.get("author") or "—"
    duration = _format_duration(info.get("duration"))

    available_formats: set[str] = set()
    for f in info.get("formats") or []:
        fmt = f.get("format")
        if fmt:
            available_formats.add(fmt)

    text = i18n.t(
        lang,
        "downloader.select_youtube_format",
        title=safe_html(truncate(title, 120)),
        author=safe_html(author),
        duration=duration,
    )
    kb = youtube_formats_kb(video_id, lang=lang, available=available_formats)

    thumb = info.get("thumbnail") or (info.get("thumbnails") or {}).get("max")
    sent = None
    if thumb:
        try:
            sent = await progress.delete()
        except Exception:  # noqa: BLE001
            pass
        try:
            sent = await message.answer_photo(photo=thumb, caption=text, reply_markup=kb)
        except TelegramBadRequest:
            sent = await message.answer(text, reply_markup=kb)
    else:
        await progress.edit_text(text, reply_markup=kb)


@router.callback_query(F.data.startswith("yt:dl:"))
async def on_yt_download(
    call: CallbackQuery,
    user: User,
    lang: str,
    saverapi: SaverAPI,
    downloader: StreamDownloader,
    session: AsyncSession,
    bot,
    **_,
) -> None:
    try:
        _, _, video_id, fmt = call.data.split(":", 3)
    except ValueError:
        await call.answer()
        return

    url = f"https://youtu.be/{video_id}"
    await call.answer(i18n.t(lang, "downloader.downloading"))
    status_msg = await call.message.answer(i18n.t(lang, "downloader.downloading"))

    api_fmt = fmt  # 144|240|360|480|720|1080|mp3
    dl_repo = DownloadRepository(session)
    file_path = None
    try:
        try:
            data = await saverapi.youtube_download(url=url, fmt=api_fmt)
        except SaverAPIError as e:
            logger.warning("youtube_download failed: {}", e)
            await status_msg.edit_text(i18n.t(lang, "downloader.api_error"))
            await dl_repo.log(user.id, "youtube", url, media_type="audio" if fmt == "mp3" else "video", quality=fmt, status=DownloadStatus.FAILED, error=str(e))
            return

        dl_url: str | None = data.get("url") or data.get("download_url")
        title = data.get("title") or "—"
        author = data.get("author") or "—"
        filename = data.get("filename") or (f"{video_id}.mp3" if fmt == "mp3" else f"{video_id}.mp4")

        if not dl_url:
            await status_msg.edit_text(i18n.t(lang, "downloader.api_error"))
            return

        # Hajmni avval head bilan tekshiramiz
        head_size = await downloader.head_size(dl_url)
        if head_size and head_size > settings.max_upload_size:
            await status_msg.edit_text(i18n.t(lang, "downloader.too_large", size=human_size(head_size)))
            await dl_repo.log(user.id, "youtube", url, media_type="audio" if fmt == "mp3" else "video", quality=fmt, file_size=head_size, status=DownloadStatus.FAILED, error="too_large")
            return

        try:
            file_path = await downloader.download(dl_url, filename=filename, max_size=settings.max_upload_size)
        except OverflowError as ov:
            size_val = int(getattr(ov, "args", [0])[0] or 0)
            await status_msg.edit_text(i18n.t(lang, "downloader.too_large", size=human_size(size_val)))
            await dl_repo.log(user.id, "youtube", url, media_type="audio" if fmt == "mp3" else "video", quality=fmt, file_size=size_val, status=DownloadStatus.FAILED, error="too_large")
            return

        await status_msg.edit_text(i18n.t(lang, "downloader.uploading"))

        caption = i18n.t(
            lang,
            "downloader.success_caption",
            title=safe_html(truncate(title, 120)),
            author=safe_html(author),
            hosting="YouTube",
        )
        if settings.bot_username:
            caption += f"\n<i>{i18n.t(lang, 'downloader.downloaded_via', bot=settings.bot_username)}</i>"

        if fmt == "mp3":
            await call.message.answer_audio(
                audio=FSInputFile(file_path, filename=filename),
                title=truncate(title, 60),
                performer=truncate(author, 60),
                caption=caption,
            )
        else:
            await call.message.answer_video(
                video=FSInputFile(file_path, filename=filename),
                caption=caption,
                width=data.get("width") or 0,
                height=data.get("height") or 0,
                supports_streaming=True,
            )

        try:
            await status_msg.delete()
        except Exception:  # noqa: BLE001
            pass

        await dl_repo.log(
            user.id,
            hosting="youtube",
            url=url,
            media_type="audio" if fmt == "mp3" else "video",
            quality=fmt,
            file_size=file_path.stat().st_size if file_path else None,
            status=DownloadStatus.SUCCESS,
        )
    except Exception as e:  # noqa: BLE001
        logger.exception("yt download error: {}", e)
        try:
            await status_msg.edit_text(i18n.t(lang, "common.error"))
        except Exception:  # noqa: BLE001
            pass
        try:
            await dl_repo.log(user.id, "youtube", url, quality=fmt, status=DownloadStatus.FAILED, error=str(e)[:255])
        except Exception:  # noqa: BLE001
            pass
    finally:
        StreamDownloader.cleanup(file_path)
