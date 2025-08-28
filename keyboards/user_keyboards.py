from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

button_1 = KeyboardButton(text='🔎 Поиск продукта по коду')
button_2 = KeyboardButton(text='🛍 Посмотреть продукты')
button_3 = KeyboardButton(text='🧺 Посмотреть корзину')
button_4 = KeyboardButton(text='📦 Оформить заказ')

user_keyboard =ReplyKeyboardMarkup(keyboard=[[button_1, button_2], [button_3, button_4]],resize_keyboard=True)