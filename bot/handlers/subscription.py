"""Majburiy obuna tekshiruvini foydalanuvchi tugmasi orqali qayta tekshirish."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.types import CallbackQuery
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import ChannelRepository
from bot.middlewares.subscription import CHECK_CB, CACHE_TTL
from bot.utils.i18n import i18n


router = Router(name="subscription")


@router.callback_query(F.data == CHECK_CB)
async def on_check_sub(
    call: CallbackQuery,
    session: AsyncSession,
    redis: Redis,
    lang: str,
    bot,
    **_,
) -> None:
    repo = ChannelRepository(session)
    channels = await repo.active()
    if not channels:
        await call.answer()
        return

    missing = []
    for ch in channels:
        try:
            m = await bot.get_chat_member(ch.chat_id, call.from_user.id)
            if getattr(m, "status", None) in {"left", "kicked"}:
                missing.append(ch)
        except (TelegramBadRequest, TelegramForbiddenError):
            missing.append(ch)

    if missing:
        await call.answer(i18n.t(lang, "subscription.still_not"), show_alert=True)
        return

    await redis.set(f"subs:ok:{call.from_user.id}", b"1", ex=CACHE_TTL)
    try:
        await call.message.edit_text(i18n.t(lang, "subscription.success"))
    except Exception:  # noqa: BLE001
        await call.message.answer(i18n.t(lang, "subscription.success"))
    await call.answer()
