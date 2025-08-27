from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message,CallbackQuery
from aiogram.fsm.context import FSMContext

from database.users import User
from database.products import Product

from config import db

from keyboards.user_keyboards import user_keyboard

from states.state import SearchProductState


user_router = Router()


@user_router.message(lambda m: m.text == '🔎 Поиск продукта по коду')
async def search_product(msg:Message, state:FSMContext):
    await msg.answer('Введите код товара для поиска:')
    await state.set_state(SearchProductState.waiting_for_code)

@user_router.message(SearchProductState.waiting_for_code)
async def procces_code(msg:Message, state:FSMContext):
    code = msg.text.strip()
    product = Product(db)
    p = await product.get_product_by_code(code)

    if not p:
        await msg.answer('Not found')
    else:
        caption = (
            f"{p['title']}\n"
            f"{p['description']}\n"
            f"Цена: {p['price']}\n"
            f"Код: {p['code']}"
        )
        await msg.answer_photo(photo=p['photo_url'], caption=caption)
    await state.clear()
