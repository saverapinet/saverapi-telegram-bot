"""Redis ulanishi (FSM uchun ham, cache uchun ham)."""
from __future__ import annotations

from redis.asyncio import Redis

from bot.config import settings


def build_redis() -> Redis:
    return Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        password=settings.redis_password or None,
        decode_responses=False,
    )


def build_text_redis() -> Redis:
    """Cache kabi text ma'lumotlar uchun (decode_responses=True)."""
    return Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        db=settings.redis_db,
        password=settings.redis_password or None,
        decode_responses=True,
    )
