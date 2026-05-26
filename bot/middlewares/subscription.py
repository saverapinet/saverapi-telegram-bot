"""Majburiy obuna tekshiruvi (admin sozlamasi orqali yoqib/o'chiriladi)."""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    TelegramObject,
    Update,
)
from loguru import logger
from redis.asyncio import Redis

from bot.database.repositories import ChannelRepository, SettingRepository
from bot.utils.i18n import i18n


SUB_REQUIRED_KEY = "subscription_required"
CACHE_TTL = 60  # sekund — obuna holatini cachelash


# /start ichida ham qutqarib qoladigan callback bilan tekshiruv tugmasi yagona
CHECK_CB = "subs:check"


class SubscriptionMiddleware(BaseMiddleware):
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # admin har doim o'tadi
        if data.get("is_admin"):
            return await handler(event, data)

        bot: Bot = data.get("bot")  # type: ignore[assignment]
        session = data.get("session")
        if bot is None or session is None:
            return await handler(event, data)

        # Faqat user'dan keladigan update'lar
        tg_user = None
        message_target: Message | None = None
        callback_target: CallbackQuery | None = None

        if isinstance(event, Update):
            if event.message:
                tg_user = event.message.from_user
                message_target = event.message
            elif event.callback_query:
                tg_user = event.callback_query.from_user
                callback_target = event.callback_query
                message_target = event.callback_query.message  # type: ignore[assignment]
        if tg_user is None:
            return await handler(event, data)

        # Tekshiruv tugmasi callback'i — uni bloklamaymiz
        if callback_target and callback_target.data == CHECK_CB:
            return await handler(event, data)

        sett_repo = SettingRepository(session)
        required = await sett_repo.get_bool(SUB_REQUIRED_KEY, default=True)
        if not required:
            return await handler(event, data)

        ch_repo = ChannelRepository(session)
        channels = await ch_repo.active()
        if not channels:
            return await handler(event, data)

        # cache hit?
        cache_key = f"subs:ok:{tg_user.id}"
        if await self.redis.get(cache_key):
            return await handler(event, data)

        not_joined: list = []
        for ch in channels:
            try:
                member = await bot.get_chat_member(ch.chat_id, tg_user.id)
                status = getattr(member, "status", None)
                if status in {"left", "kicked"}:
                    not_joined.append(ch)
            except (TelegramBadRequest, TelegramForbiddenError) as e:
                logger.warning("Cannot check subscription on {}: {}", ch.chat_id, e)
                not_joined.append(ch)

        if not not_joined:
            await self.redis.set(cache_key, b"1", ex=CACHE_TTL)
            return await handler(event, data)

        lang = data.get("lang", "uz")
        text = i18n.t(lang, "subscription.required")
        kb_rows: list[list[InlineKeyboardButton]] = []
        for ch in not_joined:
            link = ch.invite_link or (f"https://t.me/{ch.username}" if ch.username else None)
            if not link:
                continue
            kb_rows.append([InlineKeyboardButton(text=f"➕ {ch.title or ch.username or ch.chat_id}", url=link)])
        kb_rows.append([InlineKeyboardButton(text=i18n.t(lang, "subscription.check"), callback_data=CHECK_CB)])
        kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)

        try:
            if callback_target:
                await callback_target.answer()
                if message_target:
                    await message_target.answer(text, reply_markup=kb)
            elif message_target:
                await message_target.answer(text, reply_markup=kb)
        except Exception:  # noqa: BLE001
            pass
        return None
