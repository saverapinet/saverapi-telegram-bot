from __future__ import annotations

from typing import Sequence

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Channel


class ChannelRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self,
        chat_id: int,
        username: str | None = None,
        title: str | None = None,
        invite_link: str | None = None,
    ) -> Channel:
        existing = await self.session.scalar(select(Channel).where(Channel.chat_id == chat_id))
        if existing:
            existing.username = username
            existing.title = title
            existing.invite_link = invite_link
            existing.is_active = True
            await self.session.commit()
            return existing
        ch = Channel(
            chat_id=chat_id,
            username=username,
            title=title,
            invite_link=invite_link,
            is_active=True,
        )
        self.session.add(ch)
        await self.session.commit()
        return ch

    async def remove(self, channel_id: int) -> bool:
        result = await self.session.execute(delete(Channel).where(Channel.id == channel_id))
        await self.session.commit()
        return (result.rowcount or 0) > 0

    async def toggle(self, channel_id: int) -> bool:
        ch = await self.session.scalar(select(Channel).where(Channel.id == channel_id))
        if not ch:
            return False
        ch.is_active = not ch.is_active
        await self.session.commit()
        return ch.is_active

    async def all(self) -> Sequence[Channel]:
        rows = await self.session.execute(select(Channel).order_by(Channel.id))
        return rows.scalars().all()

    async def active(self) -> Sequence[Channel]:
        rows = await self.session.execute(
            select(Channel).where(Channel.is_active.is_(True)).order_by(Channel.id)
        )
        return rows.scalars().all()

    async def get(self, channel_id: int) -> Channel | None:
        return await self.session.scalar(select(Channel).where(Channel.id == channel_id))
