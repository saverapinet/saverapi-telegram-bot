"""Inline klaviaturalar."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.utils.i18n import LANG_FLAGS, LANG_NAMES, SUPPORTED, i18n


# ---------------- LANGUAGE ----------------

def language_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for code in SUPPORTED:
        kb.button(
            text=f"{LANG_FLAGS[code]} {LANG_NAMES[code]}",
            callback_data=f"setlang:{code}",
        )
    kb.adjust(3)
    return kb.as_markup()


# ---------------- YOUTUBE FORMATS ----------------

YT_VIDEO_FORMATS = ("144", "240", "360", "480", "720", "1080")


def youtube_formats_kb(video_id: str, lang: str, available: set[str] | None = None) -> InlineKeyboardMarkup:
    """Format tugmalari. callback: yt:dl:{video_id}:{format}"""
    kb = InlineKeyboardBuilder()
    for f in YT_VIDEO_FORMATS:
        if available is not None and f"{f}p" not in available and f not in available:
            continue
        kb.button(text=f"🎬 {f}p", callback_data=f"yt:dl:{video_id}:{f}")
    kb.button(text=i18n.t(lang, "downloader.youtube_audio"), callback_data=f"yt:dl:{video_id}:mp3")
    kb.adjust(3, 3, 1)
    return kb.as_markup()


# ---------------- SHAZAM TOP ----------------

SHAZAM_COUNTRIES: list[tuple[str, str]] = [
    ("🇺🇿 Uzbekistan", "uz"),
    ("🇷🇺 Russia", "ru"),
    ("🇰🇿 Kazakhstan", "kz"),
    ("🇺🇸 USA", "us"),
    ("🇬🇧 UK", "gb"),
    ("🇹🇷 Turkey", "tr"),
    ("🇩🇪 Germany", "de"),
    ("🇫🇷 France", "fr"),
    ("🇮🇹 Italy", "it"),
    ("🇪🇸 Spain", "es"),
    ("🇺🇦 Ukraine", "ua"),
    ("🇧🇷 Brazil", "br"),
    ("🇮🇳 India", "in"),
    ("🇯🇵 Japan", "jp"),
    ("🇰🇷 Korea", "kr"),
    ("🇨🇳 China", "cn"),
    ("🇮🇩 Indonesia", "id"),
    ("🇲🇽 Mexico", "mx"),
    ("🇦🇪 UAE", "ae"),
    ("🇸🇦 Saudi Arabia", "sa"),
    ("🇦🇷 Argentina", "ar"),
    ("🇨🇦 Canada", "ca"),
    ("🇦🇺 Australia", "au"),
    ("🇵🇱 Poland", "pl"),
    ("🇳🇱 Netherlands", "nl"),
    ("🇹🇭 Thailand", "th"),
    ("🇻🇳 Vietnam", "vn"),
    ("🇮🇷 Iran", "ir"),
    ("🇪🇬 Egypt", "eg"),
    ("🇿🇦 South Africa", "za"),
]


def top_countries_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for label, code in SHAZAM_COUNTRIES:
        kb.button(text=label, callback_data=f"top:c:{code}:1")
    kb.adjust(2)
    return kb.as_markup()


def top_list_kb(country: str, page: int, total_pages: int, songs_on_page: list[tuple[int, str]], lang: str) -> InlineKeyboardMarkup:
    """songs_on_page: [(position, "title - artist"), ...]
    Bittasini bossa: top:p:{country}:{position}:{page}  -> mp3 yuklash
    Pagination: top:c:{country}:{page}
    """
    kb = InlineKeyboardBuilder()
    for pos, label in songs_on_page:
        kb.button(text=f"🎧 {pos}", callback_data=f"top:p:{country}:{pos}:{page}")
    kb.adjust(5)

    nav = InlineKeyboardBuilder()
    if page > 1:
        nav.button(text=i18n.t(lang, "common.prev"), callback_data=f"top:c:{country}:{page - 1}")
    nav.button(text=f"{page}/{total_pages}", callback_data="noop")
    if page < total_pages:
        nav.button(text=i18n.t(lang, "common.next"), callback_data=f"top:c:{country}:{page + 1}")
    nav.adjust(3)

    back = InlineKeyboardBuilder()
    back.button(text=i18n.t(lang, "common.back"), callback_data="top:countries")
    back.button(text=i18n.t(lang, "common.close"), callback_data="close")
    back.adjust(2)

    kb.attach(nav)
    kb.attach(back)
    return kb.as_markup()


# ---------------- ADMIN ----------------

def admin_main_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "admin.menu.stats"), callback_data="adm:stats")
    kb.button(text=i18n.t(lang, "admin.menu.users"), callback_data="adm:users:1")
    kb.button(text=i18n.t(lang, "admin.menu.channels"), callback_data="adm:channels")
    kb.button(text=i18n.t(lang, "admin.menu.broadcast"), callback_data="adm:bc:start")
    kb.button(text=i18n.t(lang, "admin.menu.settings"), callback_data="adm:settings")
    kb.button(text=i18n.t(lang, "common.close"), callback_data="close")
    kb.adjust(2, 2, 1, 1)
    return kb.as_markup()


def admin_back_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:home")
    return kb.as_markup()


def admin_stats_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "admin.stats.refresh"), callback_data="adm:stats")
    kb.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:home")
    kb.adjust(2)
    return kb.as_markup()


def admin_settings_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "admin.settings.toggle_sub"), callback_data="adm:set:togglesub")
    kb.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:home")
    kb.adjust(1)
    return kb.as_markup()


def admin_channels_kb(channels, lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for ch in channels:
        title = ch.title or ch.username or str(ch.chat_id)
        kb.button(text=f"🗑 {title}", callback_data=f"adm:ch:del:{ch.id}")
        kb.button(text=f"🔁", callback_data=f"adm:ch:tog:{ch.id}")
    kb.adjust(2)
    add = InlineKeyboardBuilder()
    add.button(text=i18n.t(lang, "admin.channels.add"), callback_data="adm:ch:add")
    add.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:home")
    add.adjust(2)
    kb.attach(add)
    return kb.as_markup()


def admin_users_pager(page: int, total_pages: int, lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    if page > 1:
        kb.button(text=i18n.t(lang, "common.prev"), callback_data=f"adm:users:{page - 1}")
    kb.button(text=f"{page}/{total_pages}", callback_data="noop")
    if page < total_pages:
        kb.button(text=i18n.t(lang, "common.next"), callback_data=f"adm:users:{page + 1}")
    kb.adjust(3)
    extra = InlineKeyboardBuilder()
    extra.button(text=i18n.t(lang, "admin.users.search"), callback_data="adm:users:search")
    extra.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:home")
    extra.adjust(2)
    kb.attach(extra)
    return kb.as_markup()


def admin_user_actions(user, lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(
        text=i18n.t(lang, "admin.users.unban" if user.is_banned else "admin.users.ban"),
        callback_data=f"adm:user:ban:{user.tg_id}",
    )
    kb.button(
        text=i18n.t(lang, "admin.users.remove_admin" if user.is_admin else "admin.users.make_admin"),
        callback_data=f"adm:user:adm:{user.tg_id}",
    )
    kb.button(text=i18n.t(lang, "admin.menu.back"), callback_data="adm:users:1")
    kb.adjust(2, 1)
    return kb.as_markup()


def broadcast_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "admin.broadcast.send"), callback_data="adm:bc:go")
    kb.button(text=i18n.t(lang, "common.cancel"), callback_data="adm:home")
    kb.adjust(2)
    return kb.as_markup()


def close_kb(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=i18n.t(lang, "common.close"), callback_data="close")
    return kb.as_markup()
