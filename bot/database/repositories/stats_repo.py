from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import ActivityLog, DownloadLog, User


class StatsRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def log_activity(self, tg_id: int, action: str) -> None:
        self.session.add(ActivityLog(user_tg_id=tg_id, action=action))
        await self.session.commit()

    # ---- Users ----
    async def users_total(self) -> int:
        return (await self.session.scalar(select(func.count(User.id)))) or 0

    async def users_new(self, since: datetime) -> int:
        return (
            await self.session.scalar(
                select(func.count(User.id)).where(User.created_at >= since)
            )
        ) or 0

    async def users_active(self, since: datetime) -> int:
        return (
            await self.session.scalar(
                select(func.count(func.distinct(ActivityLog.user_tg_id))).where(
                    ActivityLog.event_at >= since
                )
            )
        ) or 0

    # ---- Downloads ----
    async def downloads_count(self, since: datetime | None = None) -> int:
        stmt = select(func.count(DownloadLog.id))
        if since is not None:
            stmt = stmt.where(DownloadLog.created_at >= since)
        return (await self.session.scalar(stmt)) or 0

    async def downloads_by_hosting(self, since: datetime | None = None) -> dict[str, int]:
        stmt = select(DownloadLog.hosting, func.count(DownloadLog.id)).group_by(DownloadLog.hosting)
        if since is not None:
            stmt = stmt.where(DownloadLog.created_at >= since)
        rows = await self.session.execute(stmt)
        return {h: c for h, c in rows.all()}

    # ---- Composite snapshot ----
    async def snapshot(self) -> dict:
        now = datetime.now(timezone.utc)
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)

        total_users = await self.users_total()
        users_h = await self.users_new(hour_ago)
        users_d = await self.users_new(day_ago)
        users_w = await self.users_new(week_ago)
        users_m = await self.users_new(month_ago)

        active_h = await self.users_active(hour_ago)
        active_d = await self.users_active(day_ago)
        active_m = await self.users_active(month_ago)

        dl_total = await self.downloads_count()
        dl_h = await self.downloads_count(hour_ago)
        dl_d = await self.downloads_count(day_ago)
        dl_w = await self.downloads_count(week_ago)
        dl_m = await self.downloads_count(month_ago)

        hostings = await self.downloads_by_hosting(month_ago)

        return {
            "users": {
                "total": total_users,
                "hour": users_h,
                "day": users_d,
                "week": users_w,
                "month": users_m,
                "active_hour": active_h,
                "active_day": active_d,
                "active_month": active_m,
            },
            "downloads": {
                "total": dl_total,
                "hour": dl_h,
                "day": dl_d,
                "week": dl_w,
                "month": dl_m,
                "by_hosting_30d": hostings,
            },
        }
