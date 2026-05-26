"""Bot va Dispatcher ob'ektlarini yig'ish (cloud yoki local Bot API)."""
from __future__ import annotations

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import DefaultKeyBuilder, RedisStorage

from bot.config import settings
from bot.utils.redis_client import build_redis, build_text_redis


def build_bot() -> Bot:
    if settings.use_local_api:
        api_server = TelegramAPIServer.from_base(
            settings.local_api_url,
            is_local=True,
        )
        session = AiohttpSession(api=api_server)
    else:
        session = AiohttpSession()
    return Bot(
        token=settings.bot_token,
        session=session,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True),
    )


def build_dispatcher(redis_for_fsm) -> Dispatcher:
    storage = RedisStorage(
        redis=redis_for_fsm,
        key_builder=DefaultKeyBuilder(with_bot_id=True, with_destiny=True),
    )
    return Dispatcher(storage=storage)


__all__ = ["build_bot", "build_dispatcher", "build_redis", "build_text_redis"]
