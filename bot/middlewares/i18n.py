"""Har bir handler'ga `_` (translator) va `lang` ni uzatadi."""
from __future__ import annotations

from functools import partial
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from bot.config import settings
from bot.utils.i18n import i18n


class I18nMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        lang = data.get("lang") or settings.default_language
        data["lang"] = lang
        data["_"] = partial(i18n.t, lang)
        return await handler(event, data)
