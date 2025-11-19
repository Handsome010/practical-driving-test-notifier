import asyncio
import time
import random
import logging
from typing import Optional, Union

from selenium.common import NoSuchElementException
from selenium.webdriver.common.by import By
import json
from selenium.webdriver.support.wait import WebDriverWait
from selenium import webdriver

from src.core.audio_service import AudioService
from src.core.finder_service import FinderService
from src.presentation.bot import TelegramBot
from src.shared.config import settings, SECRET_JKS_PATH, messages, parse_url_settings
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

logger = logging.getLogger(__name__)


class SessionAuthentificateExeception(Exception):
    pass


class MVCParser:
    def __init__(self, finder_service: FinderService, telegram_bot: TelegramBot, audio_service: Optional[AudioService] = None):
        self.options = webdriver.ChromeOptions()
        self.__create_options()
        self.browser = webdriver.Chrome(
            service = Service(ChromeDriverManager().install()),
            options=self.options
        )
        self.telegram_bot:TelegramBot = telegram_bot
        self.finder_service:FinderService = finder_service
        self.audio_service:Optional[AudioService] = audio_service
        self.parse_path:str = parse_url_settings.get_full_data_queue_path
        self.parse_days_path:str = parse_url_settings.get_days_queue_path
        self.__authentificate_tab, self.__api_tab = self.__generate_tabs()
        self.default_timeout:int = 50
        self.departament_id:Optional[int] = None

        logger.info("MVCParser initialized")

    def __create_options(self):
        if not settings.VIEW_BROWSER:
            logger.info("MVCParser CREATE_OPTIONS True")
            self.options.add_argument("--headless")
            self.options.add_argument("--window-size=1920,1080")
            self.options.add_argument("--disable-gpu")
            self.options.add_argument("--no-sandbox")
            self.options.add_argument("--disable-dev-shm-usage")

            # Головне — ці 2:
            self.options.add_argument("--start-maximized")
            self.options.add_argument("--force-device-scale-factor=1")

            # І це — вирішує 90% headless багів:
            self.options.add_argument("--disable-blink-features=AutomationControlled")
            self.options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)\
             AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        else:
            logger.info("MVCParser CREATE_OPTIONS False")

    def __generate_tabs(self):
        authentificate_tab = self.browser.current_window_handle
        self.browser.switch_to.new_window()
        api_tab = self.browser.current_window_handle
        logger.info("Tabs created: auth_tab and api_tab")
        return authentificate_tab, api_tab

    async def __bank_id_connect(self):
        url = self.browser.current_url
        logger.info(f"BankID connect check URL: {url}")

        if url.startswith("https://id.gov.ua/?response_type=code"):
            self.__bank_id_page()

        if url == "https://id.gov.ua/bankid-nbu-auth":
            self.__chose_bank_page()

        if url == "https://binbu.privatbank.ua/BiNbu/views/index.html":
            logger.info("Waiting Private24 authentication")
            await self.telegram_bot.send_notificate(
                message="Відскануйте код через Private24",
                users_notificate=settings.USER_API_KEYS[0:]
            )
            self.__wait_from_agree_button()

        if url.startswith("https://id.gov.ua/bankid-auth-callback"):
            logger.info("Confirming BankID user data")
            self.__confirm_send_bank_id_user_data()
            time.sleep(10)

    def __get_days_from_data(self, department_id: int) -> Union[dict,str]:
        url = self.parse_days_path.format(departmentId=department_id)
        logger.info(f"Requesting days data: {url}")

        if self.browser.current_window_handle != self.__api_tab:
            self.browser.switch_to.window(self.__api_tab)

        time.sleep(2)
        self.browser.get(url)
        time.sleep(2)

        html_data = self.browser.find_element(By.TAG_NAME, "body").text
        data = self.__create_data(html_data)

        logger.info("Days data successfully parsed")
        return data

    def __electr_subscribe_file(self):
        url = self.browser.current_url
        logger.info(f"Entering electronic signature page: {url}")

        try:
            if url.startswith("https://id.gov.ua/?response_type=code"):
                btn = self.browser.find_elements(By.CLASS_NAME, "a1")[0].is_enabled()
                if btn:
                    try:
                        res = self.browser.find_element(By.ID, "CybotCookiebotDialogBodyButtonAccept")
                        if res and res.is_enabled():
                            res.click()
                            logger.info("Cookie accepted")
                    except NoSuchElementException:
                        logger.warning("Cookie button not found")

                self.browser.find_elements(By.CLASS_NAME, "a1")[0].click()

            time.sleep(5)

            if self.browser.current_url == "https://id.gov.ua/euid-auth-js":
                self.browser.find_element(By.ID, "PKeyFileInput").send_keys(SECRET_JKS_PATH.as_posix())
                time.sleep(5)
                self.browser.find_element(By.ID, "PKeyPassword").send_keys(settings.JKS_PASSWORD)
                time.sleep(2)
                self.browser.find_element(By.ID, "id-app-login-sign-form-file-key-sign-button").click()
                logger.info("Key file submitted")
                self.__wait_from_agree_button(id="btnAcceptUserDataAgreement")

        except Exception as ex:
            logger.exception(f"Error in electronic signature: {ex}")

    async def authentificate(self):
        logger.info("Starting authentication flow")

        if self.browser.current_window_handle != self.__authentificate_tab:
            self.browser.switch_to.window(self.__authentificate_tab)

        self.__first_page()
        self.__electr_subscribe_file()

    def __first_page(self):
        logger.info("Opening first auth page")
        self.browser.get("https://eqn.hsc.gov.ua/cabinet")
        time.sleep(5)

        if self.browser.current_url == "https://eqn.hsc.gov.ua/cabinet":
            logger.error("Authentication error: already authenticated session")
            raise SessionAuthentificateExeception("This Session is Authentificate")

        self.browser.find_element(By.CLASS_NAME, "PrivateSwitchBase-input").click()
        time.sleep(3)
        self.browser.find_elements(By.TAG_NAME, "button")[-1].click()
        time.sleep(1)

    def __bank_id_page(self):
        logger.info("BankID page detected, clicking next")
        self.browser.find_elements(By.CLASS_NAME, "a1")[1].click()
        time.sleep(1)

    def __chose_bank_page(self):
        logger.info("Choosing bank for BankID")
        self.__wait_and_click(By.ID, "selBankConnect-button", 0, self.default_timeout)
        time.sleep(1)
        self.__wait_and_click(By.ID, "ui-id-2", 0, self.default_timeout)
        time.sleep(1)
        self.__wait_and_click(By.TAG_NAME, "button", -1, self.default_timeout)

    def __wait_from_agree_button(self, id: str = "agree"):
        logger.info(f"Waiting for agree button: {id}")
        agree_button = WebDriverWait(self.browser, 300).until(
            EC.element_to_be_clickable((By.ID, id))
        )

        agree_button.click()
        logger.info("Agree button clicked")
        time.sleep(4)

    def __confirm_send_bank_id_user_data(self):
        logger.info("Sending confirmation for BankID")
        self.browser.find_element(By.CLASS_NAME, "btn-user-data") \
            .find_elements(By.TAG_NAME, "button")[0].click()

    @staticmethod
    def __create_data(html_data: str):
        return json.loads(html_data)

    def __wait_and_click(self, by: str, value: str, index: int, timeout: int = None):
        if timeout is None:
            timeout = self.default_timeout

        logger.info(f"Waiting for elements {by}={value} at index {index}")

        WebDriverWait(self.browser, timeout).until(
            EC.presence_of_all_elements_located((by, value))
        )
        elements = self.browser.find_elements(by, value)

        if len(elements) <= index:
            logger.error(f"Index {index} out of bounds for elements {value} (length {len(elements)})")
            raise IndexError(f"Index {index} out of bounds")

        WebDriverWait(self.browser, timeout).until(
            EC.element_to_be_clickable(elements[index])
        ).click()

        logger.info(f"Clicked element {value} at index {index}")

    def __cabinet_queue(self):
        logger.info("Opening cabinet queue page")

        if self.browser.current_window_handle != self.__authentificate_tab:
            self.browser.switch_to.window(self.__authentificate_tab)

        self.browser.get("https://eqn.hsc.gov.ua/cabinet/queue")
        time.sleep(10)

        if self.browser.current_url == "https://eqn.hsc.gov.ua/cabinet/queue":
            logger.info("Queue detected, selecting menu buttons")
            time.sleep(5)
            self.__wait_and_click(By.TAG_NAME, "button", 2)
            time.sleep(3)
            self.__wait_and_click(By.TAG_NAME, "button", 1)
            time.sleep(3)
            self.__wait_and_click(By.TAG_NAME, "button", 3)
            time.sleep(3)


    def get_departament_id(self)-> int:
        if self.browser.current_window_handle != self.__api_tab:
            self.browser.switch_to.window(self.__api_tab)
        if self.departament_id is None:
            self.browser.get(self.parse_path)
            time.sleep(3)
            html_data = self.browser.find_element(By.TAG_NAME, "body").text
            data = self.__create_data(html_data)
            if data == "Unauthorized":
                return data
            departament_id = self.finder_service.get_service_number(data=data)
            self.departament_id = departament_id
            return departament_id
        else:
            return self.departament_id

    async def get_data(self):
        logger.info("Starting loop to get queue data")
        await self.telegram_bot.send_notificate(
            message="🟢 <b>[MVC-Парсер]</b> успішно <b>запущено!</b> Розпочинаю моніторинг нових квитків на практичний іспит. 🚗💨"
        )

        while True:
            if self.browser.current_window_handle != self.__api_tab:
                self.browser.switch_to.window(self.__api_tab)

            if self.departament_id is None:
                data = self.get_departament_id()
                logger.info(f"Departament ID: {data}")
                if not isinstance(data, str):
                    continue
            else:
                data:dict = self.__get_days_from_data(department_id=self.departament_id)

            if data == "Unauthorized":
                logger.warning("Unauthorized – re-auth needed")

                try:
                    await self.authentificate()
                    time.sleep(10)
                except SessionAuthentificateExeception:
                    logger.info("Session already authenticated")
                finally:
                    self.__cabinet_queue()
            else:
                result = self.finder_service.filter_data_from_departament(data=data)
                if result.reason is None:
                    logger.info("Result is None")
                elif result.reason == "Increase":
                    logger.info("Detected increase in tickets")
                    msg = messages.increate_message.format(
                            total_crease=result.total_crease,
                            count_date_available = result.count_date_available,
                            service_center_number=str(self.finder_service.get_service_tsc()),
                            actual_data=result.actual_data,
                        )
                    await self.telegram_bot.send_notificate(
                        message= msg
                    )

                    if self.audio_service is not None:
                        self.audio_service.resume_music()

                elif result.reason == "Decrease":
                    logger.info("Detected decrease in tickets")

                    await self.telegram_bot.send_notificate(
                        message=messages.decreate_message.format(
                            total_crease=abs(result.total_crease),
                            count_date_available = result.count_date_available,
                            actual_data = result.actual_data,
                            service_center_number=str(self.finder_service.get_service_tsc()),
                        )
                    )

            time_sleep_random = random.randint(5, 10)
            logger.info(f"Sleeping {time_sleep_random}s before next iteration")
            await asyncio.sleep(time_sleep_random)

