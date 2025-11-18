from typing import List, Union

from aiogram import Bot
import asyncio

from aiogram.enums import ParseMode

from src.shared.config import settings
import logging

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self,bot:Bot,retry_count:int=3,timeout:int=3):
        self.bot = bot
        self.__retry_count = retry_count
        self.__timeout = timeout

    async def send_notificate(self,message:str,users_notificate:Union[str,List[str]] = settings.USER_API_KEYS):
        for chat_id in users_notificate:
            result = await self.retry_send_message(command=self.bot.send_message,text=message,chat_id=int(chat_id),parse_mode=ParseMode.HTML)
            if result == "Sent successfully":
                logger.info("Sent successfully chat_id {}".format(chat_id))


    async def retry_send_message(self, command, *args, **kwargs):
        retry_now = 0
        while retry_now < self.__retry_count:
            try:
                await command(*args,**kwargs)
                return "Sent successfully"
            except Exception as e:
                logger.info(f"Exception {e}",)
                retry_now += 1
                await asyncio.sleep(self.__timeout)
        await asyncio.sleep(0.05)

    async def send_photo_message(self, img_url:str, message:str):
        await self.retry_send_message(command=self.bot.send_photo,photo=img_url,parse_mode=ParseMode.HTML,caption=message,chat_id=settings.USER_API_KEYS[0])
