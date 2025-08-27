from aiogram.types import ReplyKeyboardMarkup, KeyboardButton,InlineKeyboardMarkup,InlineKeyboardButton

button_1 = KeyboardButton(text='➕ Добавить продукт')
button_2 = KeyboardButton(text='👥 Посмотреть пользователей')
button_3 = KeyboardButton(text='📦 Посмотреть заказы')
button_4 = KeyboardButton(text='🛍 Посмотреть продукты')

button_5 = InlineKeyboardButton(text='📝 Обновить',callback_data='update')
button_6 = InlineKeyboardButton(text='❌ Удалить',callback_data='delete')

admin_keyboard = ReplyKeyboardMarkup(keyboard=[[button_1,button_2], [button_3,button_4]])

admin_inline_kb = InlineKeyboardMarkup(inline_keyboard=[[button_5,button_6]])

