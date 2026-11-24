"""file_id rejimida botga keladigan xizmat media-xabarlarini e'tiborsiz qoldiradi.

`/youtube-telegram-base` faylni botga yetkazib beradi — shu payt botga matnsiz
video/audio xabar kelishi mumkin. Unga javob bermaslik kerak (obuna so'rovi,
flood ogohlantirishi ham javob hisoblanadi), shuning uchun bunday xabarlar
boshqa middleware'larga yetmasdan tashlab yuboriladi.

Adminlar bundan mustasno: ular broadcast uchun media yuboradi. Oddiy
foydalanuvchining media xabari uchun botda baribir handler yo'q.
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject, Update

from bot.config import settings


def is_service_media(message: Message | None, admin_ids: list[int]) -> bool:
    if message is None or message.text:
        return False
    if not (message.video or message.audio or message.document or message.animation):
        return False
    sender = message.from_user
    return not (sender and sender.id in admin_ids)


class ServiceMediaMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Update) and is_service_media(event.message, settings.admin_ids):
            return None
        return await handler(event, data)
