"""Reply klaviaturalar (asosiy menyu)."""
from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from bot.utils.i18n import i18n


def main_menu_kb(lang: str, is_admin: bool = False) -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="🎵 /top")
    kb.button(text="ℹ️ /help")
    kb.button(text="🌐 /lang")
    if is_admin:
        kb.button(text="🛠 /admin")
    kb.adjust(3, 1)
    return kb.as_markup(resize_keyboard=True, input_field_placeholder=i18n.t(lang, "start.send_url"))


def remove_kb() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
