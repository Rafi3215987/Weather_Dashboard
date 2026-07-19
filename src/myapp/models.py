from pydantic import BaseModel



class City(BaseModel):
    name: str
    latitude: float
    longitude: float
    country: str
    timezone: str


class GeocodingResponse(BaseModel):
    results: list[City] | None = None


class CurrentUnits(BaseModel):
    temperature_2m: str
    relative_humidity_2m: str
    apparent_temperature: str
    weather_code: str
    wind_speed_10m: str
    pressure_msl: str


class CurrentWeather(BaseModel):
    time: str
    temperature_2m: float
    relative_humidity_2m: int
    apparent_temperature: float
    weather_code: int
    wind_speed_10m: float
    pressure_msl: float


class DailyUnits(BaseModel):
    time: str
    temperature_2m_max: str
    temperature_2m_min: str
    precipitation_sum: str
    wind_speed_10m_max: str
    weather_code: str


class DailyForecast(BaseModel):
    time: list[str]
    temperature_2m_max: list[float]
    temperature_2m_min: list[float]
    precipitation_sum: list[float]
    wind_speed_10m_max: list[float]
    weather_code: list[int]

class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str

    current_units: CurrentUnits
    current: CurrentWeather

    daily_units: DailyUnits
    daily: DailyForecast