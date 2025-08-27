from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message,CallbackQuery
from aiogram.fsm.context import FSMContext

from database.users import User
from database.products import Product

from config import db

from keyboards.admin_keyboards import admin_keyboard,admin_inline_kb
from keyboards.user_keyboards import user_keyboard

import string
import random

from states.state import AddProductState

admin_router = Router()

def generate_numeric_code(length: int = 8) -> str:
    return ''.join(random.choice(string.digits) for _ in range(length))

@admin_router.message(Command('start'))
async def start_handler(msg:Message):
    u1 = User(msg.from_user.id,msg.from_user.username,msg.from_user.full_name, db)
    user = await u1.get_user()
    if not user:
        await u1.save()
    
    if await u1.check_status():
        await msg.answer('Добро пожаловать, админ!',reply_markup=admin_keyboard)
    else:
        await msg.answer('Добро пожаловать в наш магазин',reply_markup=user_keyboard)

@admin_router.message(lambda m: m.text == '➕ Добавить продукт')
async def add_products(msg:Message, state:FSMContext):
    await msg.answer('Введите название товара: ')
    await state.set_state(AddProductState.enter_title)

@admin_router.message(AddProductState.enter_title)
async def add_title(msg:Message,state:FSMContext):
    await state.update_data(title=msg.text)
    await msg.answer('Введите описание товара: ')
    await state.set_state(AddProductState.enter_description)

@admin_router.message(AddProductState.enter_description)
async def add_description(msg:Message, state:FSMContext):
    await state.update_data(description=msg.text)
    await msg.answer('Введите цену товара: ')
    await state.set_state(AddProductState.enter_price)

@admin_router.message(AddProductState.enter_price)
async def add_price(msg:Message, state:FSMContext):
    await state.update_data(price=msg.text)
    product_code = generate_numeric_code(8)
    await state.update_data(code=product_code)
    await msg.answer(f'Код товара сгенерирован автоматически: {product_code}\n\n Теперь отправьте фото товара:')
    await state.set_state(AddProductState.add_photo)

@admin_router.message(AddProductState.add_photo)
async def add_photo(msg:Message, state:FSMContext):
    if not msg.photo:
       await msg.answer('Отправьте фото товара: ')
       return
    
    photo_id = msg.photo[-1].file_id
    await state.update_data(photo_url=photo_id)
    data = await state.get_data()
    product = Product(db)
    products = await product.add_product(title=data['title'],description=data['description'], price=data['price'],code=data['code'], photo_url=data['photo_url'])
    await msg.answer('Товар сохраннен!')
    await state.clear()

@admin_router.message(lambda a: a.text == '👥 Посмотреть пользователей')
async def all_users(msg:Message):
    user = User(msg.from_user.id, msg.from_user.username, msg.from_user.full_name,db)
    users = await user.get_users()
    if not users:
        await msg.answer('Empty')
        return
    
    text = 'Пользователи:\n\n'
    for i, c in enumerate(users, 1):
        text += f'{i}. {c['username']} - {c['fullname']}\n'

    await msg.answer(text)



@admin_router.message(lambda a: a.text == '🛍 Посмотреть продукты')
async def all_products(msg:Message):
    product = Product(db)
    products = await product.get_products()
    if not products:
        await msg.answer('Empty')
        return
    
    for p in products:
        photo = p['photo_url']
        caption = (
            f'{p['title']}\n'
            f'{p['description']}\n'
            f'Цена: {p['price']}\n'
            f'Код: {p['code']}'
        )
        await msg.answer_photo(photo=photo, caption=caption,reply_markup=admin_inline_kb)




    











# msg.chat.id
