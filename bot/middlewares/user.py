"""Telegram user'ni DB'ga yozadi, til/admin/banned bayroqlarini hadnler'larga uzatadi."""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update

from bot.config import settings
from bot.database.models import User
from bot.database.repositories import UserRepository, StatsRepository


class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        tg_user = None
        action: str = "other"
        if isinstance(event, Update):
            if event.message:
                tg_user = event.message.from_user
                action = "message"
            elif event.callback_query:
                tg_user = event.callback_query.from_user
                action = "callback"
            elif event.inline_query:
                tg_user = event.inline_query.from_user
                action = "inline"
            elif event.my_chat_member:
                tg_user = event.my_chat_member.from_user
                action = "chat_member"
        elif isinstance(event, (Message, CallbackQuery)):
            tg_user = event.from_user
            action = "message" if isinstance(event, Message) else "callback"

        if tg_user is None or tg_user.is_bot:
            return await handler(event, data)

        session = data.get("session")
        if session is None:
            return await handler(event, data)

        user_repo = UserRepository(session)
        is_env_admin = tg_user.id in settings.admin_ids
        user_obj, _created = await user_repo.get_or_create(
            tg_id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
            last_name=tg_user.last_name,
            is_admin=is_env_admin,
        )

        # ban filtri
        if user_obj.is_banned:
            from bot.utils.i18n import i18n
            text = i18n.t(user_obj.language.value, "errors.banned")
            try:
                if isinstance(event, Update) and event.message:
                    await event.message.answer(text)
                elif isinstance(event, Update) and event.callback_query:
                    await event.callback_query.answer(text, show_alert=True)
            except Exception:  # noqa: BLE001
                pass
            return None

        data["user"] = user_obj
        data["lang"] = user_obj.language.value
        data["is_admin"] = user_obj.is_admin or is_env_admin

        # yengil activity log
        try:
            await StatsRepository(session).log_activity(tg_user.id, action)
        except Exception:  # noqa: BLE001
            pass

        return await handler(event, data)


__all__ = ["UserMiddleware", "User"]
