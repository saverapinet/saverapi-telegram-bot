"""Anti-flood: foydalanuvchini sekundga 1-2 update bilan cheklash (Redis asosida)."""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update
from redis.asyncio import Redis


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, redis: Redis, rate: float = 0.7) -> None:
        self.redis = redis
        self.rate = rate

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        tg_user = None
        if isinstance(event, Update):
            if event.message:
                tg_user = event.message.from_user
            elif event.callback_query:
                tg_user = event.callback_query.from_user
        elif isinstance(event, (Message, CallbackQuery)):
            tg_user = event.from_user
        if tg_user is None:
            return await handler(event, data)

        key = f"throttle:{tg_user.id}"
        # SET NX with TTL — atomar
        if self.rate >= 1:
            ok = await self.redis.set(key, b"1", ex=int(self.rate), nx=True)
        else:
            ok = await self.redis.set(key, b"1", px=int(self.rate * 1000), nx=True)
        if not ok:
            from bot.utils.i18n import i18n
            lang = data.get("lang", "uz")
            text = i18n.t(lang, "common.too_many_requests")
            try:
                if isinstance(event, Update) and event.message:
                    await event.message.answer(text)
                elif isinstance(event, Update) and event.callback_query:
                    await event.callback_query.answer(text, show_alert=False)
            except Exception:  # noqa: BLE001
                pass
            return None
        return await handler(event, data)
