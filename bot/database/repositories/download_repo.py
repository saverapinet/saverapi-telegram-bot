from __future__ import annotations

from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import DownloadLog, DownloadStatus


class DownloadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def log(
        self,
        user_id: int,
        hosting: str,
        url: str,
        media_type: str | None = None,
        quality: str | None = None,
        file_size: int | None = None,
        status: DownloadStatus = DownloadStatus.SUCCESS,
        error: str | None = None,
    ) -> DownloadLog:
        item = DownloadLog(
            user_id=user_id,
            hosting=hosting,
            url=url,
            media_type=media_type,
            quality=quality,
            file_size=file_size,
            status=status,
            error=error,
        )
        self.session.add(item)
        await self.session.commit()
        return item

    async def count_by_hosting(self) -> dict[str, int]:
        rows = await self.session.execute(
            select(DownloadLog.hosting, func.count(DownloadLog.id)).group_by(DownloadLog.hosting)
        )
        return {h: c for h, c in rows.all()}

    async def count_total(self) -> int:
        return (await self.session.scalar(select(func.count(DownloadLog.id)))) or 0

    async def count_success(self) -> int:
        return (
            await self.session.scalar(
                select(func.count(DownloadLog.id)).where(
                    DownloadLog.status == DownloadStatus.SUCCESS
                )
            )
        ) or 0

    async def count_failed(self) -> int:
        return (
            await self.session.scalar(
                select(func.count(DownloadLog.id)).where(
                    DownloadLog.status == DownloadStatus.FAILED
                )
            )
        ) or 0

    async def recent(self, limit: int = 10) -> Sequence[DownloadLog]:
        rows = await self.session.execute(
            select(DownloadLog).order_by(DownloadLog.id.desc()).limit(limit)
        )
        return rows.scalars().all()
