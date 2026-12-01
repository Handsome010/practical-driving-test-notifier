import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.core.finder_service import FinderService
from src.presentation.bot import TelegramBot


class FinderServiceTests(unittest.TestCase):
    def test_returns_none_when_service_center_is_not_found(self):
        finder = FinderService(tsc_name_id="0541")

        self.assertIsNone(finder.get_service_number({"data": []}))

    def test_returns_service_center_id(self):
        finder = FinderService(tsc_name_id="0541")

        self.assertEqual(
            finder.get_service_number(
                {"data": [{"name": "Київський ТСЦ 0541", "id": "123"}]}
            ),
            123,
        )


class TelegramBotTests(unittest.IsolatedAsyncioTestCase):
    async def test_start_notification_is_sent_only_once_per_bot_instance(self):
        bot = TelegramBot(bot=SimpleNamespace(send_message=AsyncMock()))
        bot.send_notificate = AsyncMock(return_value=True)

        await bot.send_start_notification_once()
        await bot.send_start_notification_once()

        bot.send_notificate.assert_awaited_once()

    async def test_send_error_is_raised_after_final_attempt(self):
        bot = TelegramBot(bot=None, retry_count=1, timeout=0)
        send_message = AsyncMock(side_effect=RuntimeError("Telegram unavailable"))

        with self.assertRaisesRegex(RuntimeError, "Telegram unavailable"):
            await bot.retry_send_message(send_message, text="hello")

        send_message.assert_awaited_once_with(text="hello")

    async def test_notification_failure_does_not_escape_bot(self):
        send_message = AsyncMock(side_effect=RuntimeError("Telegram unavailable"))
        bot = TelegramBot(
            bot=SimpleNamespace(send_message=send_message),
            retry_count=1,
            timeout=0,
        )

        sent = await bot.send_notificate("hello", users_notificate=[123])

        self.assertFalse(sent)
        send_message.assert_awaited_once()


if __name__ == "__main__":
    unittest.main()
