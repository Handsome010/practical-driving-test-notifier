from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(
    name="Handler Router",
)

@router.message(CommandStart)
async def start(message:Message):
    await message.answer(
        "<b>🥳 Вітаю!</b>\n\n"
        "Я проінформую Вас, коли буде знайдено квиток у сервісний центр, який Ви ввели у <b>налаштуваннях</b>.\n\n"
        "---"
        "⚙️ <b>Налаштування chat_id</b>\n"
        "Якщо Ви ще не вставили свій ідентифікатор чату (<code>USER_API_KEYS</code>) у файл <code>.env</code> для отримання сповіщень, то <b>ось він</b>:\n\n"
        f"<code>{message.chat.id}</code>",
        parse_mode="HTML"
    )