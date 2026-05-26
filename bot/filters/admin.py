from __future__ import annotations

from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from bot.config import settings


class AdminFilter(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery, **kwargs) -> bool:
        if kwargs.get("is_admin"):
            return True
        user = event.from_user
        return bool(user and user.id in settings.admin_ids)
