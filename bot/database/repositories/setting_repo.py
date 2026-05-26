from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import BotSetting


class SettingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, key: str, default: str | None = None) -> str | None:
        row = await self.session.scalar(select(BotSetting).where(BotSetting.key == key))
        return row.value if row else default

    async def set(self, key: str, value: str | None) -> None:
        row = await self.session.scalar(select(BotSetting).where(BotSetting.key == key))
        if row is None:
            row = BotSetting(key=key, value=value)
            self.session.add(row)
        else:
            row.value = value
        await self.session.commit()

    async def get_bool(self, key: str, default: bool = False) -> bool:
        v = await self.get(key)
        if v is None:
            return default
        return v.lower() in ("1", "true", "yes", "on")

    async def set_bool(self, key: str, value: bool) -> None:
        await self.set(key, "1" if value else "0")
