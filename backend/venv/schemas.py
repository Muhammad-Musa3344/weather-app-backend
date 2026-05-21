from pydantic import BaseModel
from datetime import date

class WeatherBase(BaseModel):
    city: str
    temperature: str
    condition: str
    date: date

class WeatherCreate(WeatherBase):
    pass

class WeatherUpdate(BaseModel):
    temperature: str
    condition: str

class WeatherResponse(WeatherBase):
    id: int

    class Config:
        from_attributes = True