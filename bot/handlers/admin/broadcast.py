"""Admin: ommaviy xabar yuborish (broadcast)."""
from __future__ import annotations

import time

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories import BroadcastRepository, UserRepository
from bot.filters.admin import AdminFilter
from bot.keyboards.inline import broadcast_confirm_kb
from bot.services.broadcaster import run_broadcast
from bot.states import AdminBroadcast
from bot.utils.i18n import i18n


router = Router(name="admin.broadcast")
router.message.filter(AdminFilter())
router.callback_query.filter(AdminFilter())


@router.callback_query(F.data == "adm:bc:start")
async def cb_start(call: CallbackQuery, state: FSMContext, lang: str, **_) -> None:
    await state.set_state(AdminBroadcast.waiting_message)
    await call.message.answer(i18n.t(lang, "admin.broadcast.ask_message"))
    await call.answer()


@router.message(AdminBroadcast.waiting_message)
async def on_message(message: Message, state: FSMContext, session: AsyncSession, lang: str, **_) -> None:
    repo = UserRepository(session)
    total = await repo.count_active()
    await state.update_data(
        from_chat_id=message.chat.id,
        message_id=message.message_id,
        text=message.text if message.text and not message.entities else None,
    )
    await state.set_state(AdminBroadcast.confirming)

    confirm_text = i18n.t(lang, "admin.broadcast.confirm", total=total)
    await message.answer(confirm_text, reply_markup=broadcast_confirm_kb(lang))


@router.callback_query(F.data == "adm:bc:go", AdminBroadcast.confirming)
async def cb_go(call: CallbackQuery, state: FSMContext, session: AsyncSession, lang: str, bot, **_) -> None:
    data = await state.get_data()
    await state.clear()
    repo = UserRepository(session)
    total_users = await repo.count_active()

    progress_msg = await call.message.answer(i18n.t(lang, "admin.broadcast.started"))
    started = time.monotonic()
    bc_repo = BroadcastRepository(session)
    bc = await bc_repo.create(
        admin_tg_id=call.from_user.id,
        from_chat_id=data.get("from_chat_id"),
        message_id=data.get("message_id"),
        text=data.get("text"),
        total=total_users,
    )

    last_edit = 0.0

    async def _on_progress(done: int, ok: int, fail: int) -> None:
        nonlocal last_edit
        now = time.monotonic()
        if now - last_edit < 1.5:
            return
        last_edit = now
        try:
            await progress_msg.edit_text(
                i18n.t(lang, "admin.broadcast.progress", done=done, total=total_users, ok=ok, fail=fail)
            )
        except Exception:  # noqa: BLE001
            pass

    result = await run_broadcast(
        bot=bot,
        from_chat_id=data.get("from_chat_id"),
        message_id=data.get("message_id"),
        text=data.get("text"),
        progress=_on_progress,
    )

    await bc_repo.finish(bc.id, success=result.ok, failed=result.fail)
    elapsed = int(time.monotonic() - started)
    await progress_msg.edit_text(
        i18n.t(
            lang,
            "admin.broadcast.finished",
            total=result.total,
            ok=result.ok,
            fail=result.fail,
            sec=elapsed,
        )
    )
    await call.answer()
