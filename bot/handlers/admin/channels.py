"""Admin: majburiy obuna kanallarini boshqarish."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import ChannelRepository
from bot.filters.admin import AdminFilter
from bot.keyboards.inline import admin_back_kb, admin_channels_kb
from bot.states import AdminChannels
from bot.utils.format import safe_html
from bot.utils.i18n import i18n


router = Router(name="admin.channels")
router.message.filter(AdminFilter())
router.callback_query.filter(AdminFilter())


def _format(lang: str, channels) -> str:
    title = i18n.t(lang, "admin.channels.title")
    if not channels:
        return f"{title}\n\n{i18n.t(lang, 'admin.channels.empty')}"
    rows = []
    for idx, ch in enumerate(channels, 1):
        name = safe_html(ch.title or (f"@{ch.username}" if ch.username else str(ch.chat_id)))
        status = i18n.t(lang, "admin.channels.status_on" if ch.is_active else "admin.channels.status_off")
        rows.append(i18n.t(lang, "admin.channels.row", idx=idx, title=name, status=status))
    return f"{title}\n\n" + "\n".join(rows)


@router.callback_query(F.data == "adm:channels")
async def cb_list(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    repo = ChannelRepository(session)
    channels = await repo.all()
    text = _format(lang, channels)
    try:
        await call.message.edit_text(text, reply_markup=admin_channels_kb(channels, lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=admin_channels_kb(channels, lang))
    await call.answer()


@router.callback_query(F.data == "adm:ch:add")
async def cb_add_prompt(call: CallbackQuery, state: FSMContext, lang: str, **_) -> None:
    await state.set_state(AdminChannels.waiting_input)
    await call.message.answer(i18n.t(lang, "admin.channels.ask_input"))
    await call.answer()


@router.message(AdminChannels.waiting_input)
async def on_add(message: Message, state: FSMContext, session: AsyncSession, lang: str, bot, **_) -> None:
    await state.clear()
    raw = (message.text or "").strip()
    chat_ref: int | str
    if raw.startswith("-100") and raw.lstrip("-").isdigit():
        chat_ref = int(raw)
    elif raw.lstrip("-").isdigit():
        chat_ref = int(raw)
    else:
        # https://t.me/foo, t.me/foo, @foo, foo  -> "@foo"
        for prefix in ("https://", "http://"):
            if raw.startswith(prefix):
                raw = raw[len(prefix):]
                break
        for prefix in ("t.me/", "telegram.me/"):
            if raw.startswith(prefix):
                raw = raw[len(prefix):]
                break
        if not raw.startswith("@"):
            raw = "@" + raw
        chat_ref = raw

    try:
        chat = await bot.get_chat(chat_ref)
        me = await bot.get_me()
        member = await bot.get_chat_member(chat.id, me.id)
        if getattr(member, "status", None) not in {"administrator", "creator"}:
            await message.answer(i18n.t(lang, "admin.channels.bot_not_admin"))
            return
        invite_link = chat.invite_link
        if not invite_link and chat.username:
            invite_link = f"https://t.me/{chat.username}"
        if not invite_link:
            try:
                invite = await bot.create_chat_invite_link(chat.id)
                invite_link = invite.invite_link
            except (TelegramBadRequest, TelegramForbiddenError):
                pass
    except (TelegramBadRequest, TelegramForbiddenError) as e:
        await message.answer(f"{i18n.t(lang, 'admin.channels.bot_not_admin')}\n<code>{e}</code>")
        return

    repo = ChannelRepository(session)
    ch = await repo.add(
        chat_id=chat.id,
        username=chat.username,
        title=chat.title or (chat.full_name if hasattr(chat, "full_name") else None),
        invite_link=invite_link,
    )
    await message.answer(i18n.t(lang, "admin.channels.added", title=ch.title or str(ch.chat_id)))
    channels = await repo.all()
    await message.answer(_format(lang, channels), reply_markup=admin_channels_kb(channels, lang))


@router.callback_query(F.data.startswith("adm:ch:del:"))
async def cb_del(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    ch_id = int(call.data.split(":")[-1])
    await ChannelRepository(session).remove(ch_id)
    channels = await ChannelRepository(session).all()
    text = _format(lang, channels)
    try:
        await call.message.edit_text(text, reply_markup=admin_channels_kb(channels, lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=admin_channels_kb(channels, lang))
    await call.answer("🗑")


@router.callback_query(F.data.startswith("adm:ch:tog:"))
async def cb_toggle(call: CallbackQuery, session: AsyncSession, lang: str, **_) -> None:
    ch_id = int(call.data.split(":")[-1])
    await ChannelRepository(session).toggle(ch_id)
    channels = await ChannelRepository(session).all()
    text = _format(lang, channels)
    try:
        await call.message.edit_text(text, reply_markup=admin_channels_kb(channels, lang))
    except Exception:  # noqa: BLE001
        await call.message.answer(text, reply_markup=admin_channels_kb(channels, lang))
    await call.answer("🔁")
