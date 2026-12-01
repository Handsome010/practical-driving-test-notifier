import asyncio
import logging
from typing import Awaitable, Callable, List, Union

from aiogram import Bot
from aiogram.enums import ParseMode

from src.shared.config import settings

logger = logging.getLogger(__name__)

START_NOTIFICATION = (
    "🟢 <b>[MVC-Парсер]</b> успішно <b>запущено!</b> "
    "Розпочинаю моніторинг нових квитків на практичний іспит. 🚗💨"
)


class TelegramBot:
    def __init__(self, bot: Bot, retry_count: int = 3, timeout: int = 3):
        if retry_count < 1:
            raise ValueError("retry_count must be at least 1")
        if timeout < 0:
            raise ValueError("timeout cannot be negative")
        self.bot = bot
        self.__retry_count = retry_count
        self.__timeout = timeout
        self.__start_notification_sent = False

    async def send_start_notification_once(self) -> None:
        if self.__start_notification_sent:
            return

        self.__start_notification_sent = True
        await self.send_notificate(START_NOTIFICATION)

    async def send_notificate(
        self,
        message: str,
        users_notificate: Union[str, List[str]] = settings.USER_API_KEYS,
    ) -> bool:
        sent_to_all = True
        for chat_id in users_notificate:
            try:
                await self.retry_send_message(
                    command=self.bot.send_message,
                    text=message,
                    chat_id=int(chat_id),
                    parse_mode=ParseMode.HTML,
                )
                logger.info("Sent successfully chat_id %s", chat_id)
            except Exception:
                logger.exception("Failed to notify chat_id %s", chat_id)
                sent_to_all = False
        return sent_to_all

    async def retry_send_message(
        self,
        command: Callable[..., Awaitable[object]],
        *args: object,
        **kwargs: object,
    ) -> None:
        last_error: Exception | None = None
        for attempt in range(self.__retry_count):
            try:
                await command(*args, **kwargs)
                return
            except Exception as error:
                last_error = error
                logger.warning(
                    "Telegram send failed (attempt %s/%s): %s",
                    attempt + 1,
                    self.__retry_count,
                    error,
                )
                if attempt + 1 < self.__retry_count:
                    await asyncio.sleep(self.__timeout)

        if last_error is not None:
            raise last_error
