from aiogram.fsm.state import StatesGroup,State

class AddProductState(StatesGroup):
    enter_title = State()
    enter_description = State()
    enter_price = State()
    enter_code = State()
    add_photo = State()

class SearchProductState(StatesGroup):
    waiting_for_code = State()

class UpdateProduct(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_price = State()
    waiting_for_photo = State()