"""Universal yuklab oluvchi: Instagram, TikTok, X, Facebook, va boshqalar.

Bu router YouTube'dan boshqa barcha hosting'lar uchun ishlaydi.
"""
from __future__ import annotations

from typing import Any

from aiogram import F, Router
from aiogram.types import (
    FSInputFile,
    InputMediaPhoto,
    InputMediaVideo,
    Message,
)
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import settings
from bot.database.models import DownloadStatus, User
from bot.database.repositories import DownloadRepository
from bot.filters.url import UrlFilter
from bot.services.downloader import StreamDownloader
from bot.services.saverapi import SaverAPI, SaverAPIError
from bot.utils.format import human_size, safe_html, truncate
from bot.utils.i18n import i18n


router = Router(name="downloader")


# YouTube router avval tutib oladi; shu yerga boshqa hosting'lar tushadi.
@router.message(UrlFilter(exclude=("youtube",)))
async def handle_link(
    message: Message,
    url: str,
    hosting: str,
    user: User,
    lang: str,
    saverapi: SaverAPI,
    downloader: StreamDownloader,
    session: AsyncSession,
    **_,
) -> None:
    status = await message.answer(i18n.t(lang, "downloader.processing"))
    dl_repo = DownloadRepository(session)
    try:
        data = await saverapi.universal(url)
    except SaverAPIError as e:
        logger.warning("universal API failed: {}", e)
        await status.edit_text(i18n.t(lang, "downloader.api_error"))
        await dl_repo.log(user.id, hosting, url, status=DownloadStatus.FAILED, error=str(e)[:255])
        return
    except Exception as e:  # noqa: BLE001
        logger.exception("universal exception: {}", e)
        await status.edit_text(i18n.t(lang, "common.error"))
        return

    if not data or data.get("error"):
        await status.edit_text(i18n.t(lang, "downloader.unsupported"))
        return

    api_hosting = data.get("hosting") or hosting
    media_type = (data.get("type") or "video").lower()
    caption_text = truncate(data.get("caption") or "", 700)
    base_caption = i18n.t(
        lang,
        "downloader.success_caption",
        title=safe_html(truncate(caption_text or api_hosting.title(), 200)) or api_hosting,
        author=safe_html(api_hosting),
        hosting=api_hosting,
    )
    if settings.bot_username:
        base_caption += f"\n<i>{i18n.t(lang, 'downloader.downloaded_via', bot=settings.bot_username)}</i>"

    try:
        # ALBUM
        if media_type == "album" or data.get("medias"):
            medias = data.get("medias") or []
            await _send_album(message, medias, base_caption, lang, dl_repo, user, url, api_hosting, downloader)
        else:
            dl_url = data.get("download_url") or data.get("url")
            if not dl_url:
                await status.edit_text(i18n.t(lang, "downloader.unsupported"))
                return
            await _send_single(message, dl_url, media_type, base_caption, lang, dl_repo, user, url, api_hosting, downloader, data.get("thumb"))
        try:
            await status.delete()
        except Exception:  # noqa: BLE001
            pass
    except Exception as e:  # noqa: BLE001
        logger.exception("downloader send error: {}", e)
        try:
            await status.edit_text(i18n.t(lang, "common.error"))
        except Exception:  # noqa: BLE001
            pass
        try:
            await dl_repo.log(user.id, api_hosting, url, status=DownloadStatus.FAILED, error=str(e)[:255])
        except Exception:  # noqa: BLE001
            pass


async def _send_single(
    message: Message,
    dl_url: str,
    media_type: str,
    caption: str,
    lang: str,
    dl_repo: DownloadRepository,
    user: User,
    src_url: str,
    hosting: str,
    downloader: StreamDownloader,
    thumb_url: str | None = None,
) -> None:
    # Hajmni avval tekshirib olamiz
    head_size = await downloader.head_size(dl_url)
    if head_size and head_size > settings.max_upload_size:
        await message.answer(i18n.t(lang, "downloader.too_large", size=human_size(head_size)))
        await dl_repo.log(user.id, hosting, src_url, media_type=media_type, file_size=head_size, status=DownloadStatus.FAILED, error="too_large")
        return

    file_path = None
    try:
        try:
            file_path = await downloader.download(dl_url, max_size=settings.max_upload_size)
        except OverflowError as ov:
            size_val = int(getattr(ov, "args", [0])[0] or 0)
            await message.answer(i18n.t(lang, "downloader.too_large", size=human_size(size_val)))
            await dl_repo.log(user.id, hosting, src_url, media_type=media_type, file_size=size_val, status=DownloadStatus.FAILED, error="too_large")
            return

        if media_type == "image":
            await message.answer_photo(photo=FSInputFile(file_path), caption=caption)
        elif media_type == "audio":
            await message.answer_audio(audio=FSInputFile(file_path), caption=caption)
        else:
            await message.answer_video(video=FSInputFile(file_path), caption=caption, supports_streaming=True)

        await dl_repo.log(
            user.id,
            hosting=hosting,
            url=src_url,
            media_type=media_type,
            file_size=file_path.stat().st_size if file_path else None,
            status=DownloadStatus.SUCCESS,
        )
    finally:
        StreamDownloader.cleanup(file_path)


async def _send_album(
    message: Message,
    medias: list[dict],
    caption: str,
    lang: str,
    dl_repo: DownloadRepository,
    user: User,
    src_url: str,
    hosting: str,
    downloader: StreamDownloader,
) -> None:
    await message.answer(i18n.t(lang, "downloader.instagram_album", n=len(medias)))

    # Telegram media group: max 10 elem
    chunks: list[list[dict]] = [medias[i : i + 10] for i in range(0, len(medias), 10)]
    saved_total = 0
    failures = 0

    for chunk in chunks:
        files: list = []
        local_paths = []
        try:
            input_list = []
            for idx, m in enumerate(chunk):
                m_type = (m.get("type") or "image").lower()
                m_url = m.get("download_url") or m.get("url")
                if not m_url:
                    continue
                try:
                    p = await downloader.download(m_url, max_size=settings.max_upload_size)
                except OverflowError:
                    failures += 1
                    continue
                local_paths.append(p)
                cap = caption if idx == 0 and chunk is chunks[0] else None
                if m_type == "video":
                    input_list.append(InputMediaVideo(media=FSInputFile(p), caption=cap, supports_streaming=True))
                else:
                    input_list.append(InputMediaPhoto(media=FSInputFile(p), caption=cap))

            if input_list:
                await message.answer_media_group(media=input_list)
                saved_total += len(input_list)
        finally:
            for p in local_paths:
                StreamDownloader.cleanup(p)

    status = DownloadStatus.SUCCESS if saved_total else DownloadStatus.FAILED
    await dl_repo.log(
        user.id,
        hosting=hosting,
        url=src_url,
        media_type="album",
        status=status,
        error=f"failures={failures}" if failures else None,
    )


# Agar matn URL emas bo'lsa — ko'rsatma
@router.message(F.text & ~F.text.startswith("/"))
async def fallback_text(message: Message, lang: str, **_) -> None:
    await message.answer(i18n.t(lang, "downloader.no_url"))
