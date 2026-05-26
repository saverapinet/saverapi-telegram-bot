"""Asosiy buyruqlar: /start, /help, /lang, til tanlash callback."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.models import Language, User
from bot.database.repositories import UserRepository
from bot.keyboards.inline import close_kb, language_kb
from bot.keyboards.reply import main_menu_kb
from bot.utils.i18n import LANG_NAMES, i18n


router = Router(name="common")


@router.message(CommandStart())
async def cmd_start(message: Message, user: User, lang: str, is_admin: bool, **_) -> None:
    text = i18n.t(lang, "start.greeting", name=user.first_name or "👋")
    await message.answer(text, reply_markup=main_menu_kb(lang, is_admin=is_admin))


@router.message(Command("help"))
async def cmd_help(message: Message, lang: str, **_) -> None:
    text = f"{i18n.t(lang, 'help.title')}\n\n{i18n.t(lang, 'help.body')}"
    await message.answer(text)


@router.message(Command("lang"))
async def cmd_lang(message: Message, lang: str, **_) -> None:
    await message.answer(i18n.t(lang, "language.title"), reply_markup=language_kb())


@router.callback_query(F.data.startswith("setlang:"))
async def on_set_lang(call: CallbackQuery, session: AsyncSession, **_) -> None:
    code = call.data.split(":", 1)[1]
    if code not in ("uz", "ru", "en"):
        await call.answer()
        return
    repo = UserRepository(session)
    await repo.set_language(call.from_user.id, code)
    new_lang = code
    name = LANG_NAMES.get(code, code)
    try:
        await call.message.edit_text(i18n.t(new_lang, "language.changed", name=name))
    except Exception:  # noqa: BLE001
        await call.message.answer(i18n.t(new_lang, "language.changed", name=name))
    await call.answer()


@router.callback_query(F.data == "close")
async def on_close(call: CallbackQuery, **_) -> None:
    try:
        await call.message.delete()
    except Exception:  # noqa: BLE001
        try:
            await call.message.edit_reply_markup()
        except Exception:  # noqa: BLE001
            pass
    await call.answer()


@router.callback_query(F.data == "noop")
async def on_noop(call: CallbackQuery, **_) -> None:
    await call.answer()
