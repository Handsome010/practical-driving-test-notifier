from pathlib import Path
from typing import List, Union

from pydantic import field_validator, BaseModel
from pydantic_settings import SettingsConfigDict,BaseSettings



PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_FILE_PATH = PROJECT_ROOT / ".env"
IMAGE_FILE_PATH = PROJECT_ROOT / "src" / "static"
MUSIC_FILE_PATH = PROJECT_ROOT / "src" / "static" / "music" / "music.mp3"


class ParseURLSettings(BaseSettings):
    get_days_queue_path:str = f"https://eqn.hsc.gov.ua/api/v2/equeue/days?serviceId=49&departmentId={{departmentId}}"
    get_full_data_queue_path:str = "https://eqn.hsc.gov.ua/api/v2/equeue/departments?serviceId=49"



class Settings(BaseSettings):
    BOT_API_KEY:str = "<BOT_API_KEY>"
    USER_API_KEYS:List[int] = []

    RETRY_TIME_SECONDS:int = 5

    JKS_PASSWORD:str = "<PASSWORD>"
    SERVICE_CENTER:str = "<NUMBER OF SERVICE>"
    AUDIO_SERVICE:bool = False
    VIEW_BROWSER:bool = False
    SECRET_JKS_NAME:str = "secret_jks.jks"

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @field_validator('USER_API_KEYS', mode='before')
    @classmethod
    def split_api_keys(cls, v):
        """Перетворює рядок ключів, розділених комою, на список."""
        if isinstance(v, (str,int)):
            v = str(v)
            res =  [int(key.strip()) for key in v.split(',') if key.strip()]
            return res

        return v

class Messages(BaseModel):
    decreate_message: str = f"""
🚨 <b>УВАГА! КІЛЬКІСТЬ ЗМЕНШИЛАСЬ!</b>
    
🏢 Сервісний Центр (СЦ): <b>№{{service_center_number}}</b>
        
📉 <b>Залишок талонів:</b>
<b>{{count_date_available}}</b>
    
🗓 <b>Дати, на які можна записатись :</b>
{{actual_data}}
    
⏳ Слідкуй за оновленнями, щоб не втратити можливість зловити талон!!
    """
    increate_message: str = f"""
🎉 <b>⚡️ ЩОЙНО З'ЯВИЛИСЯ НОВІ ТАЛОНИ! ⚡️</b>
    
🏢 Сервісний Центр (СЦ): <code>№{{service_center_number}}</code>
    
✅ Знайдено <b>{{total_crease}}</b> свіжих талонів, які щойно стали доступні!
    
🗓 <b>Дати, на які можна записатись:</b>
<pre>{{actual_data}}</pre>
    
✨ <b>Всього Відкритих Талонів (Актуальний Залишок):</b> <code>{{count_date_available}}</code>
—
🔔 <b>Дійте негайно!</b> Талони розбирають дуже швидко! ⏳
"""

settings = Settings()

SECRET_JKS_PATH = PROJECT_ROOT / "src" / "static" / "secret_jks" / settings.SECRET_JKS_NAME


parse_url_settings = ParseURLSettings()
messages = Messages()

