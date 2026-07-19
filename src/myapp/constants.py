"""
Application constants
"""


GEOCODING_BASE_URL = "https://geocoding-api.open-meteo.com/v1"

WEATHER_BASE_URL = "https://api.open-meteo.com/v1"



CURRENT_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "apparent_temperature",
    "weather_code",
    "wind_speed_10m",
    "pressure_msl",
]

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "weather_code",
]



CITY_CSV = "data/cities.csv"

CURRENT_WEATHER_CSV = "data/current_weather.csv"

FORECAST_WEATHER_CSV = "data/forecast_weather.csv"

EXPORT_FOLDER = "data/exports"




WMO_CODES = {

    0: "Clear sky",

    1: "Mainly clear",

    2: "Partly cloudy",

    3: "Overcast",

    45: "Fog",

    48: "Depositing rime fog",

    51: "Light drizzle",

    53: "Moderate drizzle",

    55: "Dense drizzle",

    61: "Slight rain",

    63: "Moderate rain",

    65: "Heavy rain",

    71: "Slight snow",

    73: "Moderate snow",

    75: "Heavy snow",

    80: "Slight rain showers",

    81: "Moderate rain showers",

    82: "Violent rain showers",

    95: "Thunderstorm",

    96: "Thunderstorm with slight hail",

    99: "Thunderstorm with heavy hail",
}




MENU = """
===========================================
        WEATHER ANALYTICS DASHBOARD
===========================================

1. Summary Table

2. Temperature Comparison

3. Humidity Analysis

4. 7-Day Forecast

5. Filter Cities by Temperature

6. Re-fetch Fresh Data

7. Export Analysis to CSV

0. Exit

===========================================
"""