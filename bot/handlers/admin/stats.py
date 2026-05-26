"""Admin: statistika."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import StatsRepository
from bot.filters.admin import AdminFilter
from bot.keyboards.inline import admin_stats_kb
from bot.utils.format import safe_html
from bot.utils.i18n import i18n


router = Router(name="admin.stats")
router.callback_query.filter(AdminFilter())


def _format(lang: str, snap: dict) -> str:
    u = snap["users"]
    d = snap["downloads"]
    title = i18n.t(lang, "admin.stats.title")
    users_block = i18n.t(lang, "admin.stats.users", **u)
    dl_block = i18n.t(
        lang,
        "admin.stats.downloads",
        total=d["total"],
        hour=d["hour"],
        day=d["day"],
        week=d["week"],
        month=d["month"],
    )
    rows = d.get("by_hosting_30d") or {}
    rows_text = "\n".join(f"• {safe_html(k)}: <b>{v}</b>" for k, v in sorted(rows.items(), key=lambda x: -x[1])) or "—"
    hostings_block = i18n.t(lang, "admin.stats.hostings", rows=rows_text)
    return f"{title}\n\n{users_block}\n\n{dl_block}\n\n{hostings_block}"


@router.callback_query(F.data == "adm:stats")
async def cb_stats(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    snap = await StatsRepository(session).snapshot()
    text = _format(lang, snap)
    try:
        await call.message.edit_text(text, reply_markup=admin_stats_kb(lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=admin_stats_kb(lang))
    await call.answer()
