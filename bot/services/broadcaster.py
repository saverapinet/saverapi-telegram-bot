"""Foydalanuvchilarga ommaviy xabar yuborish."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import AsyncIterator, Awaitable, Callable

from aiogram import Bot
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
    TelegramAPIError,
)
from loguru import logger

from bot.database.repositories import UserRepository
from bot.database.session import async_session_maker


@dataclass
class BroadcastResult:
    total: int
    ok: int
    fail: int
    seconds: float


SendFunc = Callable[[int], Awaitable[bool]]


async def _iter_user_ids(batch_size: int = 1000) -> AsyncIterator[int]:
    offset = 0
    while True:
        async with async_session_maker() as session:
            repo = UserRepository(session)
            ids = await repo.list_active_tg_ids(batch=batch_size, offset=offset)
        if not ids:
            return
        for tid in ids:
            yield tid
        if len(ids) < batch_size:
            return
        offset += batch_size


async def run_broadcast(
    bot: Bot,
    *,
    from_chat_id: int | None,
    message_id: int | None,
    text: str | None,
    progress: Callable[[int, int, int], Awaitable[None]] | None = None,
    progress_every: int = 50,
) -> BroadcastResult:
    """from_chat_id+message_id berilsa -> copy_message. Aks holda send_message(text)."""
    total = 0
    ok = 0
    fail = 0
    started = time.monotonic()

    sem = asyncio.Semaphore(25)

    async def _send_one(uid: int) -> bool:
        nonlocal ok, fail
        try:
            if from_chat_id and message_id:
                await bot.copy_message(chat_id=uid, from_chat_id=from_chat_id, message_id=message_id)
            elif text:
                await bot.send_message(uid, text, disable_web_page_preview=True)
            else:
                return False
            ok += 1
            return True
        except TelegramRetryAfter as e:
            logger.warning("flood wait {}s for {}", e.retry_after, uid)
            await asyncio.sleep(e.retry_after + 1)
            return await _send_one(uid)
        except (TelegramForbiddenError, TelegramBadRequest):
            fail += 1
            async with async_session_maker() as s:
                await UserRepository(s).set_inactive(uid)
            return False
        except TelegramAPIError as e:
            fail += 1
            logger.warning("send fail to {}: {}", uid, e)
            return False

    async def _worker(uid: int) -> None:
        nonlocal total
        async with sem:
            await _send_one(uid)
            await asyncio.sleep(0.03)  # ~30 msg/s, soft anti-flood
            total += 1
            if progress and total % progress_every == 0:
                await progress(total, ok, fail)

    tasks: list[asyncio.Task] = []
    async for uid in _iter_user_ids():
        tasks.append(asyncio.create_task(_worker(uid)))
        if len(tasks) >= 500:
            await asyncio.gather(*tasks)
            tasks.clear()
    if tasks:
        await asyncio.gather(*tasks)

    elapsed = time.monotonic() - started
    if progress:
        await progress(total, ok, fail)
    return BroadcastResult(total=total, ok=ok, fail=fail, seconds=elapsed)
