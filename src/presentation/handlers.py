from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router(
    name="Handler Router",
)

@router.message(CommandStart)
async def start(message:Message):
    await message.answer("Привіт чим я можу тобі допомогти?")