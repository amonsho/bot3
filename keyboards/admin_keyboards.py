from aiogram.types import ReplyKeyboardMarkup, KeyboardButton,InlineKeyboardMarkup,InlineKeyboardButton

button_1 = KeyboardButton(text='➕ Добавить продукт')
button_2 = KeyboardButton(text='👥 Посмотреть пользователей')
button_3 = KeyboardButton(text='📦 Посмотреть заказы')
button_4 = KeyboardButton(text='🛍 Посмотреть продукты')



admin_keyboard = ReplyKeyboardMarkup(keyboard=[[button_1,button_2], [button_3,button_4]],resize_keyboard=True)



