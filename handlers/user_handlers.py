from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message,CallbackQuery
from aiogram.fsm.context import FSMContext

from database.users import User
from database.products import Product
from database.cart import Cart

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

@user_router.callback_query(F.data.startswith("add_cart-"))
async def add_to_cart(clb:CallbackQuery):
    product_id = int(clb.data.split("-")[1])
    user_id = clb.from_user.id

    cart = Cart(db)
    success = await cart.add_to_cart(user_id, product_id)

    if success:
        await clb.answer('Товар добавлен в корзину')
    else:
        await clb.answer('Ошибка при добавлении',show_alert=True)

@user_router.message(F.text == '🧺 Посмотреть корзину')
async def show_cart(msg:Message):
    cart = Cart(db)
    items = await cart.get_user_cart(msg.from_user.id)

    if not items:
        await msg.answer('Ваша корзина пуста')
        return
    
    text = 'Ваша корзина:\n\n'
    total = 0
    for item in items:
        subtotal = item["price"] * item['quantity']
        total += subtotal
        text += f"{item['title']} - {item['quantity']} шт. = {subtotal}\n"
        

    text += f"\n Итого: {total}"
    await msg.answer(text)
    
