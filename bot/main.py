"""Bot ishga tushirish nuqtasi."""
from __future__ import annotations

import asyncio
import signal
from contextlib import suppress

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeAllPrivateChats
from loguru import logger

from bot.config import settings
from bot.database.session import async_session_maker, dispose_db, init_db
from bot.handlers import get_router
from bot.loader import build_bot, build_dispatcher, build_redis
from bot.middlewares import (
    DbSessionMiddleware,
    I18nMiddleware,
    ServiceMediaMiddleware,
    SubscriptionMiddleware,
    ThrottlingMiddleware,
    UserMiddleware,
)
from bot.services import SaverAPI, StreamDownloader
from bot.utils.logger import setup_logger


async def set_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="🚀 Boshlash / Start"),
        BotCommand(command="top", description="🎵 Shazam Top"),
        BotCommand(command="lang", description="🌐 Til / Language"),
        BotCommand(command="help", description="ℹ️ Yordam / Help"),
    ]
    await bot.set_my_commands(commands, scope=BotCommandScopeAllPrivateChats())


def register_middlewares(dp: Dispatcher, redis) -> None:
    # Order is important: service media -> db -> user -> i18n -> throttling -> subscription
    if settings.youtube_file_id and settings.bot_username:
        dp.update.middleware(ServiceMediaMiddleware())
    dp.update.middleware(DbSessionMiddleware(async_session_maker))
    dp.update.middleware(UserMiddleware())
    dp.update.middleware(I18nMiddleware())
    dp.update.middleware(ThrottlingMiddleware(redis, rate=0.7))
    dp.update.middleware(SubscriptionMiddleware(redis))


async def _shutdown(bot: Bot, saverapi: SaverAPI, downloader: StreamDownloader, redis) -> None:
    logger.info("Shutting down...")
    with suppress(Exception):
        await saverapi.close()
    with suppress(Exception):
        await downloader.close()
    with suppress(Exception):
        await redis.aclose()
    with suppress(Exception):
        await bot.session.close()
    with suppress(Exception):
        await dispose_db()


async def main() -> None:
    setup_logger()
    logger.info(
        "SaverAPI Bot starting (local_api={}, db={}@{}, redis={})",
        settings.use_local_api,
        settings.postgres_db,
        settings.postgres_host,
        f"{settings.redis_host}:{settings.redis_port}/{settings.redis_db}",
    )

    bot = build_bot()
    redis = build_redis()
    dp = build_dispatcher(redis_for_fsm=redis)

    # Init shared services
    saverapi = SaverAPI()
    downloader = StreamDownloader()

    # DI for handlers via workflow_data
    dp["redis"] = redis
    dp["saverapi"] = saverapi
    dp["downloader"] = downloader

    register_middlewares(dp, redis)
    dp.include_router(get_router())

    # Best-effort migrations: alembic asosiy; init_db fallback
    try:
        await init_db()
    except Exception as e:  # noqa: BLE001
        logger.warning("init_db failed (ok if alembic is used): {}", e)

    await set_commands(bot)

    # Graceful shutdown
    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    def _stop(*_args) -> None:
        stop_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _stop)
        except NotImplementedError:
            pass

    polling_task = asyncio.create_task(
        dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
            handle_signals=False,
        )
    )

    try:
        await stop_event.wait()
    finally:
        polling_task.cancel()
        with suppress(asyncio.CancelledError):
            await polling_task
        await _shutdown(bot, saverapi, downloader, redis)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Stopped.")
