import datetime
from typing import Optional, List, Union

from pydantic import BaseModel, Field, model_validator, field_validator


class ResponseFilterData(BaseModel):
    reason:Optional[str] = Field(default=None)
    count_date_available:int = Field(default = 0)
    total_crease:int = Field(default = 0)
    date_available:List[dict] = []
    actual_data:str = ""

    @field_validator("date_available",mode="before")
    def validate_date_available(cls, v):
        if not isinstance(v, list):
            return []
        return v

    @model_validator(mode="after")
    def generate_actual_data_from_date_available(self):
        actual_data = ""
        if isinstance(self.date_available,list):
            now_date = datetime.datetime.now()
            for date in self.date_available:
                date_datetime =  datetime.datetime.strptime(date["date"],'%Y-%m-%dT%H:%M:%S')
                full_data = str(date_datetime.date())
                days_subtract = (date_datetime - now_date).days
                actual_data += f" - <b>{full_data}</b> (через {days_subtract + 1} днів)\n"
        self.actual_data = actual_data

        return self

