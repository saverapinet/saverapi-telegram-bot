from __future__ import annotations

from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Language, User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_tg_id(self, tg_id: int) -> User | None:
        return await self.session.scalar(select(User).where(User.tg_id == tg_id))

    async def get_or_create(
        self,
        tg_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        language: str | None = None,
        is_admin: bool = False,
    ) -> tuple[User, bool]:
        user = await self.get_by_tg_id(tg_id)
        created = False
        if user is None:
            user = User(
                tg_id=tg_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                language=Language(language) if language else Language.UZ,
                is_admin=is_admin,
            )
            self.session.add(user)
            await self.session.flush()
            created = True
        else:
            changed = False
            if username and user.username != username:
                user.username = username
                changed = True
            if first_name and user.first_name != first_name:
                user.first_name = first_name
                changed = True
            if last_name and user.last_name != last_name:
                user.last_name = last_name
                changed = True
            if is_admin and not user.is_admin:
                user.is_admin = True
                changed = True
            user.last_active_at = datetime.now(timezone.utc)
            if not user.is_active:
                user.is_active = True
                changed = True
            if changed:
                await self.session.flush()
        await self.session.commit()
        return user, created

    async def set_language(self, tg_id: int, language: str) -> None:
        await self.session.execute(
            update(User).where(User.tg_id == tg_id).values(language=Language(language))
        )
        await self.session.commit()

    async def set_banned(self, tg_id: int, banned: bool) -> None:
        await self.session.execute(
            update(User).where(User.tg_id == tg_id).values(is_banned=banned)
        )
        await self.session.commit()

    async def set_admin(self, tg_id: int, is_admin: bool) -> None:
        await self.session.execute(
            update(User).where(User.tg_id == tg_id).values(is_admin=is_admin)
        )
        await self.session.commit()

    async def set_inactive(self, tg_id: int) -> None:
        await self.session.execute(
            update(User).where(User.tg_id == tg_id).values(is_active=False)
        )
        await self.session.commit()

    async def count_all(self) -> int:
        return (await self.session.scalar(select(func.count(User.id)))) or 0

    async def count_active(self) -> int:
        return (
            await self.session.scalar(
                select(func.count(User.id)).where(
                    User.is_active.is_(True), User.is_banned.is_(False)
                )
            )
        ) or 0

    async def count_banned(self) -> int:
        return (
            await self.session.scalar(select(func.count(User.id)).where(User.is_banned.is_(True)))
        ) or 0

    async def count_by_language(self) -> dict[str, int]:
        rows = await self.session.execute(
            select(User.language, func.count(User.id)).group_by(User.language)
        )
        return {lang.value: cnt for lang, cnt in rows.all()}

    async def list_active_tg_ids(self, batch: int = 1000, offset: int = 0) -> Sequence[int]:
        rows = await self.session.execute(
            select(User.tg_id)
            .where(User.is_active.is_(True), User.is_banned.is_(False))
            .offset(offset)
            .limit(batch)
        )
        return rows.scalars().all()

    async def list_paginated(self, page: int, per_page: int = 20) -> tuple[Sequence[User], int]:
        total = await self.count_all()
        rows = await self.session.execute(
            select(User).order_by(User.id.desc()).offset((page - 1) * per_page).limit(per_page)
        )
        return rows.scalars().all(), total

    async def search(self, query: str, limit: int = 20) -> Sequence[User]:
        q = query.strip().lstrip("@")
        like = f"%{q}%"
        stmt = select(User).where(
            (User.username.ilike(like))
            | (User.first_name.ilike(like))
            | (User.last_name.ilike(like))
        )
        if q.isdigit():
            stmt = select(User).where(
                (User.tg_id == int(q))
                | (User.username.ilike(like))
                | (User.first_name.ilike(like))
            )
        rows = await self.session.execute(stmt.limit(limit))
        return rows.scalars().all()

    async def admins(self) -> Sequence[User]:
        rows = await self.session.execute(select(User).where(User.is_admin.is_(True)))
        return rows.scalars().all()
