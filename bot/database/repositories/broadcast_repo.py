from __future__ import annotations

from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Broadcast


class BroadcastRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        admin_tg_id: int,
        from_chat_id: int | None,
        message_id: int | None,
        text: str | None,
        total: int,
    ) -> Broadcast:
        b = Broadcast(
            admin_tg_id=admin_tg_id,
            from_chat_id=from_chat_id,
            message_id=message_id,
            text=text,
            total=total,
        )
        self.session.add(b)
        await self.session.commit()
        return b

    async def finish(self, broadcast_id: int, success: int, failed: int) -> None:
        b = await self.session.get(Broadcast, broadcast_id)
        if b is None:
            return
        b.success = success
        b.failed = failed
        b.finished_at = datetime.now(timezone.utc)
        await self.session.commit()

    async def recent(self, limit: int = 10) -> Sequence[Broadcast]:
        rows = await self.session.execute(
            select(Broadcast).order_by(Broadcast.id.desc()).limit(limit)
        )
        return rows.scalars().all()
