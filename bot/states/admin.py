from aiogram.fsm.state import State, StatesGroup


class AdminBroadcast(StatesGroup):
    waiting_message = State()
    confirming = State()


class AdminChannels(StatesGroup):
    waiting_input = State()


class AdminUserSearch(StatesGroup):
    waiting_query = State()
