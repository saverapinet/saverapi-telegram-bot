"""Admin: foydalanuvchilar ro'yxati, qidiruv, ban/unban, admin tayinlash."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import UserRepository
from bot.filters.admin import AdminFilter
from bot.keyboards.inline import admin_back_kb, admin_user_actions, admin_users_pager
from bot.states import AdminUserSearch
from bot.utils.format import safe_html
from bot.utils.i18n import i18n


router = Router(name="admin.users")
router.message.filter(AdminFilter())
router.callback_query.filter(AdminFilter())

PER_PAGE = 10


def _format_users(lang: str, total: int, users) -> str:
    title = i18n.t(lang, "admin.users.title", total=total)
    rows = []
    for u in users:
        uname = f"@{u.username}" if u.username else "—"
        full = f"{u.first_name or ''} {u.last_name or ''}".strip() or "—"
        flag = "🚫" if u.is_banned else ("👑" if u.is_admin else "👤")
        rows.append(
            f"{flag} <code>{u.tg_id}</code> · {safe_html(full)} · {safe_html(uname)} · {u.language.value}"
        )
    return title + "\n\n" + ("\n".join(rows) if rows else i18n.t(lang, "common.not_found"))


def _format_user(lang: str, u) -> str:
    return i18n.t(
        lang,
        "admin.users.info",
        tg_id=u.tg_id,
        username=safe_html(u.username or "—"),
        first_name=safe_html(u.first_name or ""),
        last_name=safe_html(u.last_name or ""),
        lang=u.language.value,
        is_admin="✅" if u.is_admin else "❌",
        is_banned="🚫" if u.is_banned else "✅",
        created=u.created_at.strftime("%Y-%m-%d %H:%M") if u.created_at else "—",
        last=u.last_active_at.strftime("%Y-%m-%d %H:%M") if u.last_active_at else "—",
    )


@router.callback_query(F.data.startswith("adm:users:") & ~F.data.in_({"adm:users:search"}))
async def cb_list(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    try:
        _, _, page_s = call.data.split(":", 2)
        page = max(1, int(page_s))
    except ValueError:
        await call.answer()
        return
    repo = UserRepository(session)
    users, total = await repo.list_paginated(page=page, per_page=PER_PAGE)
    total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    text = _format_users(lang, total, users)
    kb = admin_users_pager(page=page, total_pages=total_pages, lang=lang)
    try:
        await call.message.edit_text(text, reply_markup=kb)
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=kb)
    await call.answer()


@router.callback_query(F.data == "adm:users:search")
async def cb_search_start(call: CallbackQuery, state: FSMContext, lang: str, **_) -> None:
    await state.set_state(AdminUserSearch.waiting_query)
    await call.message.answer(i18n.t(lang, "admin.users.ask_query"))
    await call.answer()


@router.message(AdminUserSearch.waiting_query)
async def on_search_query(message: Message, state: FSMContext, session: AsyncSession, lang: str, **_) -> None:
    await state.clear()
    q = (message.text or "").strip()
    if not q:
        await message.answer(i18n.t(lang, "common.error"))
        return
    repo = UserRepository(session)
    if q.isdigit():
        user = await repo.get_by_tg_id(int(q))
        if user:
            await message.answer(_format_user(lang, user), reply_markup=admin_user_actions(user, lang))
            return
    users = await repo.search(q, limit=10)
    if not users:
        await message.answer(i18n.t(lang, "admin.users.not_found"), reply_markup=admin_back_kb(lang))
        return
    if len(users) == 1:
        await message.answer(_format_user(lang, users[0]), reply_markup=admin_user_actions(users[0], lang))
        return
    await message.answer(_format_users(lang, len(users), users), reply_markup=admin_back_kb(lang))


@router.callback_query(F.data.startswith("adm:user:ban:"))
async def cb_ban(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    tg_id = int(call.data.split(":")[-1])
    repo = UserRepository(session)
    user = await repo.get_by_tg_id(tg_id)
    if not user:
        await call.answer(i18n.t(lang, "admin.users.not_found"), show_alert=True)
        return
    await repo.set_banned(tg_id, not user.is_banned)
    user = await repo.get_by_tg_id(tg_id)
    await call.message.edit_text(_format_user(lang, user), reply_markup=admin_user_actions(user, lang))
    await call.answer("✅")


@router.callback_query(F.data.startswith("adm:user:adm:"))
async def cb_make_admin(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    tg_id = int(call.data.split(":")[-1])
    repo = UserRepository(session)
    user = await repo.get_by_tg_id(tg_id)
    if not user:
        await call.answer(i18n.t(lang, "admin.users.not_found"), show_alert=True)
        return
    await repo.set_admin(tg_id, not user.is_admin)
    user = await repo.get_by_tg_id(tg_id)
    await call.message.edit_text(_format_user(lang, user), reply_markup=admin_user_actions(user, lang))
    await call.answer("✅")
