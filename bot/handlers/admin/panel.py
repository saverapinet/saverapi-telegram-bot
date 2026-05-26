"""/admin — admin uy sahifasi."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.filters.admin import AdminFilter
from bot.keyboards.inline import admin_main_kb
from bot.utils.i18n import i18n


router = Router(name="admin.panel")
router.message.filter(AdminFilter())
router.callback_query.filter(AdminFilter())


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext, lang: str, **_) -> None:
    await state.clear()
    await message.answer(i18n.t(lang, "admin.panel_title"), reply_markup=admin_main_kb(lang))


@router.callback_query(F.data == "adm:home")
async def cb_home(call: CallbackQuery, state: FSMContext, lang: str, **_) -> None:
    await state.clear()
    try:
        await call.message.edit_text(i18n.t(lang, "admin.panel_title"), reply_markup=admin_main_kb(lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(i18n.t(lang, "admin.panel_title"), reply_markup=admin_main_kb(lang))
    await call.answer()
