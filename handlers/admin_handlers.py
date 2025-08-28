from aiogram import Router,F
from aiogram.filters import Command
from aiogram.types import Message,CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.users import User
from database.products import Product

from config import db

from keyboards.admin_keyboards import admin_keyboard
from keyboards.user_keyboards import user_keyboard

import string
import random

from states.state import AddProductState,UpdateProduct

from config import bot,GROUP_ID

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

# @admin_router.message()
# async def handler(msg:Message):
#     print(msg.chat.id)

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
    product_id = await product.add_product(title=data['title'],
                                         description=data['description'], 
                                         price=data['price'],
                                         code=data['code'], 
                                         photo_url=data['photo_url'])
    await msg.answer('Товар сохраннен!')
    await state.clear()

    text = f"""
Название товара: {data['title']}
Описание: {data['description']}
Цена: {data['price']}
Код товара: {data['code']}
"""
    ad_inlines = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Добавить в корзину',callback_data=f'add_cart-{product_id}')]])

    await bot.send_photo(GROUP_ID,photo=data['photo_url'],caption=text,reply_markup=ad_inlines)
    print(msg.message_id)

@admin_router.callback_query(F.data.contains('add_cart-'))
async def handler(clb:CallbackQuery):
    product_id = int(clb.data.split('-')[1])
    await clb.message.answer(f"Выбран product_id: {product_id}" )


@admin_router.message(lambda a: a.text == '👥 Посмотреть пользователей')
async def all_users(msg:Message):
    user = User(msg.from_user.id, msg.from_user.username, msg.from_user.full_name,db)
    users = await user.get_users()
    if not users:
        await msg.answer('Empty')
        return
    
    text = 'Пользователи:\n\n'
    for i, c in enumerate(users, 1):
        text += f"{i}. {c['username']} - {c['fullname']}\n"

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
            f"{p['title']}\n"
            f"{p['description']}\n"
            f"Цена: {p['price']}\n"
            f"Код: {p['code']}"
        )

        admin_inline_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Обновить", callback_data=f"update-{p['id']}"),
            InlineKeyboardButton(text="Удалить", callback_data=f"delete-{p['id']}")
        ]
        ])

        await msg.answer_photo(photo=photo, caption=caption,reply_markup=admin_inline_kb)

@admin_router.callback_query(lambda c: c.data.startswith('delete-'))
async def delete_product(clb: CallbackQuery):
    product_id = int(clb.data.split('-')[1])
    async with db.pool.acquire() as conn:
        await conn.execute("DELETE FROM products WHERE id = $1", product_id)
    await clb.answer(f"Товар ID {product_id} удалён")
    await clb.message.delete() 

@admin_router.callback_query(lambda c: c.data.startswith('update-'))
async def start_update_product(clb: CallbackQuery, state: FSMContext):
    product_id = int(clb.data.split('-')[1])
    await state.update_data(product_id=product_id)
    await clb.message.answer("Введите новое название товара:")
    await state.set_state(UpdateProduct.waiting_for_title)
    await clb.answer()

@admin_router.message(UpdateProduct.waiting_for_title)
async def set_title(msg: Message, state: FSMContext):
    await state.update_data(title=msg.text)
    await msg.answer("Введите новое описание товара:")
    await state.set_state(UpdateProduct.waiting_for_description)

@admin_router.message(UpdateProduct.waiting_for_description)
async def set_description(msg: Message, state: FSMContext):
    await state.update_data(description=msg.text)
    await msg.answer("Введите новую цену товара:")
    await state.set_state(UpdateProduct.waiting_for_price)

@admin_router.message(UpdateProduct.waiting_for_price)
async def set_price(msg: Message, state: FSMContext):
    try:
        price = float(msg.text)
        await state.update_data(price=price)
        await msg.answer("Пришлите новое фото товара:")
        await state.set_state(UpdateProduct.waiting_for_photo)
    except ValueError:
        await msg.answer("Введите корректное число для цены!")

@admin_router.message(UpdateProduct.waiting_for_photo)
async def set_photo(msg: Message, state: FSMContext):
    data = await state.get_data()
    product_id = data['product_id']
    title = data['title']
    description = data['description']
    price = data['price']

    photo_url = msg.photo[-1].file_id if msg.photo else None

    async with db.pool.acquire() as conn:
        if photo_url:
            await conn.execute("""
                UPDATE products
                SET title=$1, description=$2, price=$3, photo_url=$4
                WHERE id=$5
            """, title, description, price, photo_url, product_id)
        else:
            await conn.execute("""
                UPDATE products
                SET title=$1, description=$2, price=$3
                WHERE id=$4
            """, title, description, price, product_id)

    await msg.answer(f"Товар ID {product_id} успешно обновлён")
    await state.clear()






    











# msg.chat.id
# udalit obnovit dobavit v karzinu posmotret karzinu
