import asyncio
import logging
from aiogram import Dispatcher, Bot

from src.core.audio_service import AudioService
from src.core.finder_service import FinderService
from src.core.mvc_parser import MVCParser
from src.presentation.bot import TelegramBot
from src.shared.config import settings
from src.presentation.handlers import router as handlers_router
from src.shared.logger import logger_basic_config


bot = Bot(
    token=settings.BOT_API_KEY,
)
dp = Dispatcher()
logger = logging.getLogger("app")

async def main():
    logger.info("Init Telegram dispatcher and start polling...")
    dp.include_router(router=handlers_router)
    logger.info("Handlers access connect.")
    await dp.start_polling(bot)


async def get_data():
    logger.info("Start service MVC-parser`a...")
    telegram_bot = TelegramBot(bot=bot)
    audio_service = AudioService() if settings.AUDIO_SERVICE else None
    mvc_parser = MVCParser(
        telegram_bot=telegram_bot,
        finder_service=FinderService(
            tsc_name_id=settings.SERVICE_CENTER
        ),
        audio_service=audio_service
    )
    logger.info("MVC-parser __init__. Start get data...")
    await mvc_parser.get_data()


async def main_loop():
    logger_basic_config()
    logger.info("Start main loop (asyncio.gather)...")

    await asyncio.gather(
        main(),
        get_data()
    )


if __name__ == '__main__':
    logger.info("Start App...")
    asyncio.run(main_loop())
