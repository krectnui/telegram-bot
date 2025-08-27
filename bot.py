import logging
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums import ParseMode

# Загрузка переменных окружения
load_dotenv()

# Настройки
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@your_channel_username")

# Инициализация бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Клавиатура с кнопкой "Проверить подписку"
check_sub_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check_subscription")]
    ]
)

# Функция проверки подписки
async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        logging.error(f"Ошибка проверки подписки: {e}")
        return False

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    
    if await check_subscription(user_id):
        await message.answer(
            "👋 Добро пожаловать! Спасибо за подписку!\n\n"
            "Теперь вы можете пользоваться ботом!",
            parse_mode=ParseMode.HTML
        )
    else:
        await message.answer(
            f"📢 Для использования бота необходимо подписаться на наш канал: {CHANNEL_USERNAME}\n\n"
            "После подписки нажмите кнопку ниже для проверки:",
            reply_markup=check_sub_keyboard,
            parse_mode=ParseMode.HTML
        )

# Обработчик нажатия на кнопку проверки подписки
@dp.callback_query(lambda c: c.data == "check_subscription")
async def check_sub_callback(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    
    if await check_subscription(user_id):
        await callback_query.message.edit_text(
            "👋 Добро пожаловать! Спасибо за подписку!\n\n"
            "Теперь вы можете пользоваться ботом!",
            parse_mode=ParseMode.HTML
        )
        await callback_query.answer("Подписка подтверждена! ✅")
    else:
        await callback_query.answer(
            "Вы еще не подписались на канал! ❌\n\n"
            "Пожалуйста, подпишитесь и попробуйте снова.",
            show_alert=True
        )

# Запуск бота
async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())