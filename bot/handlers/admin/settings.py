"""Admin: bot sozlamalari (majburiy obunani yoqish/o'chirish va h.k.)."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import SettingRepository
from bot.filters.admin import AdminFilter
from bot.keyboards.inline import admin_settings_kb
from bot.middlewares.subscription import SUB_REQUIRED_KEY
from bot.utils.i18n import i18n


router = Router(name="admin.settings")
router.callback_query.filter(AdminFilter())


async def _text(lang: str, session: AsyncSession) -> str:
    sett = SettingRepository(session)
    state = await sett.get_bool(SUB_REQUIRED_KEY, default=True)
    state_text = i18n.t(lang, "admin.settings.on" if state else "admin.settings.off")
    title = i18n.t(lang, "admin.settings.title")
    sub = i18n.t(lang, "admin.settings.sub_required", state=state_text)
    return f"{title}\n\n{sub}"


@router.callback_query(F.data == "adm:settings")
async def cb_settings(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    try:
        await call.message.edit_text(await _text(lang, session), reply_markup=admin_settings_kb(lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(await _text(lang, session), reply_markup=admin_settings_kb(lang))
    await call.answer()


@router.callback_query(F.data == "adm:set:togglesub")
async def cb_toggle_sub(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    sett = SettingRepository(session)
    current = await sett.get_bool(SUB_REQUIRED_KEY, default=True)
    await sett.set_bool(SUB_REQUIRED_KEY, not current)
    try:
        await call.message.edit_text(await _text(lang, session), reply_markup=admin_settings_kb(lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(await _text(lang, session), reply_markup=admin_settings_kb(lang))
    await call.answer("✅")
