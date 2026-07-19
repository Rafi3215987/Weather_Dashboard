
import csv
import os
import asyncio

import pandas as pd

from api_client import APIClient
from models import (
    City,
    GeocodingResponse,
    WeatherResponse,
)

from constants import (
    GEOCODING_BASE_URL,
    WEATHER_BASE_URL,
    CURRENT_VARIABLES,
    DAILY_VARIABLES,
    CITY_CSV,
    CURRENT_WEATHER_CSV,
    FORECAST_WEATHER_CSV,
    EXPORT_FOLDER,
    WMO_CODES,
    MENU
)

from logger import setup_logger


class WeatherDashboard:

    def __init__(self):

        self.logger = setup_logger()

        self.api = APIClient()

        self.current_df = pd.DataFrame()

        self.forecast_df = pd.DataFrame()
 

    def read_cities(self) -> list[str]:

        self.logger.info(
            "Reading cities from %s",
            CITY_CSV,
        )

        cities = []

        with open(
            CITY_CSV,
            newline="",
            encoding="utf-8",
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                cities.append(row["city"])

        self.logger.info(
            "Loaded %d cities",
            len(cities),
        )

        return cities
    
     

    def data_exists(self) -> bool:

        return (
            os.path.exists(CURRENT_WEATHER_CSV)
            and
            os.path.exists(FORECAST_WEATHER_CSV)
        )
      

    async def geocode_city(self, city_name: str) -> City | None:

        self.logger.info("Geocoding %s...", city_name)

        params = {
            "name": city_name,
            "count": 1,
            "language": "en",
            "format": "json",
        }

        try:

            response = await self.api.get(
                base_url=GEOCODING_BASE_URL,
                endpoint="/search",
                params=params,
            )

            geocoding = GeocodingResponse.model_validate(response)

            if not geocoding.results:

                self.logger.warning(
                    "%s was not found.",
                    city_name,
                )

                return None

            city = geocoding.results[0]

            self.logger.info(
                "%s -> (%.4f, %.4f)",
                city.name,
                city.latitude,
                city.longitude,
            )

            return city

        except Exception as e:

            self.logger.error(
                "Failed to geocode %s : %s",
                city_name,
                e,
            )

            return None
        

    async def geocode_all(self) -> list[City]:

        city_names = self.read_cities()

        self.logger.info(
            "Geocoding %d cities...",
            len(city_names),
        )

        tasks = [
            self.geocode_city(city)
            for city in city_names
        ]

        results = await asyncio.gather(*tasks)

        cities = [
            city
            for city in results
            if city is not None
        ]

        self.logger.info(
            "Successfully geocoded %d cities.",
            len(cities),
        )

        return cities
    

    async def fetch_weather(
        self,
        city: City,
    ) -> WeatherResponse | None:

        self.logger.info(
            "Fetching weather for %s...",
            city.name,
        )

        params = {

            "latitude": city.latitude,

            "longitude": city.longitude,

            "current": ",".join(CURRENT_VARIABLES),

            "daily": ",".join(DAILY_VARIABLES),

            "timezone": city.timezone,

            "forecast_days": 7,

        }

        try:

            response = await self.api.get(

                base_url=WEATHER_BASE_URL,

                endpoint="/forecast",

                params=params,

            )

            weather = WeatherResponse.model_validate(
                response
            )

            self.logger.info(
                "Weather received for %s",
                city.name,
            )

            return weather

        except Exception as e:

            self.logger.error(
                "Failed to fetch weather for %s : %s",
                city.name,
                e,
            )

            return None
        
        

    async def fetch_all_weather(
        self,
        cities: list[City],
    ) -> list[tuple[City, WeatherResponse]]:

        self.logger.info(
            "Fetching weather for %d cities...",
            len(cities),
        )

        tasks = [

            self.fetch_weather(city)

            for city in cities

        ]

        responses = await asyncio.gather(*tasks)

        weather_data = [

            (city, weather)

            for city, weather in zip(cities, responses)

            if weather is not None

        ]

        self.logger.info(
            "Weather successfully downloaded for %d cities.",
            len(weather_data),
        )

        return weather_data
    
        # ==========================================
    # Save Current Weather
    # ==========================================

    def save_current_csv(
        self,
        weather_data: list[tuple[City, WeatherResponse]]
    ) -> None:

        self.logger.info(
            "Saving current weather..."
        )

        with open(
            CURRENT_WEATHER_CSV,
            "w",
            newline="",
            encoding="utf-8",
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "City",
                "Country",
                "Timezone",
                "Temperature",
                "Humidity",
                "Apparent Temperature",
                "Pressure",
                "Wind Speed",
                "Weather Code",
            ])

            for city, weather in weather_data:

                current = weather.current

                writer.writerow([
                    city.name,
                    city.country,
                    city.timezone,
                    current.temperature_2m,
                    current.relative_humidity_2m,
                    current.apparent_temperature,
                    current.pressure_msl,
                    current.wind_speed_10m,
                    current.weather_code,
                ])

        self.logger.info(
            "Current weather saved."
        )

            # ==========================================
    # Save Forecast
    # ==========================================

    def save_forecast_csv(
        self,
        weather_data: list[tuple[City, WeatherResponse]]
    ) -> None:

        self.logger.info(
            "Saving forecast..."
        )

        with open(
            FORECAST_WEATHER_CSV,
            "w",
            newline="",
            encoding="utf-8",
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "City",
                "Date",
                "Max Temp",
                "Min Temp",
                "Precipitation",
                "Max Wind Speed",
                "Weather Code",
            ])

            for city, weather in weather_data:

                daily = weather.daily

                for i in range(len(daily.time)):

                    writer.writerow([
                        city.name,
                        daily.time[i],
                        daily.temperature_2m_max[i],
                        daily.temperature_2m_min[i],
                        daily.precipitation_sum[i],
                        daily.wind_speed_10m_max[i],
                        daily.weather_code[i],
                    ])

        self.logger.info(
            "Forecast saved."
        )

            # ==========================================
    # Load DataFrames
    # ==========================================

    def load_dataframes(self) -> None:

        self.logger.info(
            "Loading CSV files..."
        )

        self.current_df = pd.read_csv(
            CURRENT_WEATHER_CSV
        )

        self.forecast_df = pd.read_csv(
            FORECAST_WEATHER_CSV
        )

        self.logger.info(
            "Loaded %d current records.",
            len(self.current_df),
        )

        self.logger.info(
            "Loaded %d forecast records.",
            len(self.forecast_df),
        )

            # ==========================================
    # Summary Table
    # ==========================================

    def summary_table(self):

        self.logger.info("Displaying summary table...")

        print()

        print(self.current_df.to_string(index=False))

        print()

            # ==========================================
    # Temperature Comparison
    # ==========================================

    def temperature_comparison(self):

        self.logger.info(
            "Temperature comparison"
        )

        df = self.current_df.sort_values(
            by="Temperature",
            ascending=False
        )

        print()

        print(
            df[
                [
                    "City",
                    "Temperature",
                    "Apparent Temperature",
                ]
            ].to_string(index=False)
        )

        print()

            # ==========================================
    # Humidity Analysis
    # ==========================================

    def humidity_analysis(self):

        self.logger.info(
            "Humidity analysis"
        )

        highest = self.current_df.loc[
            self.current_df["Humidity"].idxmax()
        ]

        lowest = self.current_df.loc[
            self.current_df["Humidity"].idxmin()
        ]

        average = self.current_df["Humidity"].mean()

        print()

        print(
            f"Highest Humidity : "
            f"{highest['City']} "
            f"({highest['Humidity']}%)"
        )

        print(
            f"Lowest Humidity : "
            f"{lowest['City']} "
            f"({lowest['Humidity']}%)"
        )

        print(
            f"Average Humidity : "
            f"{average:.2f}%"
        )

        print()

           # ==========================================
    # Forecast
    # ==========================================

    def forecast(self, city_name: str) -> None:

        self.logger.info(
            "Showing forecast for %s",
            city_name,
        )

        df = self.forecast_df[
            self.forecast_df["City"].str.lower()
            ==
            city_name.lower()
        ]

        if df.empty:

            print(f"\nNo forecast found for '{city_name}'.\n")

            return

        print()

        print(df.to_string(index=False))

        print()

            # ==========================================
    # Filter Temperature
    # ==========================================

        # ==========================================
    # Filter Temperature
    # ==========================================

    def filter_temperature(
        self,
        minimum_temperature: float,
    ) -> None:

        self.logger.info(
            "Filtering cities above %.1f°C",
            minimum_temperature,
        )

        df = self.current_df[
            self.current_df["Temperature"]
            >=
            minimum_temperature
        ]

        if df.empty:

            print(
                "\nNo cities matched your criteria.\n"
            )

            return

        print()

        print(df.to_string(index=False))

        print()

            # ==========================================
    # Menu
    # ==========================================

        # ==========================================
    # Export Current Data
    # ==========================================

    def export_csv(
        self,
        filename: str,
    ) -> None:

        if not filename.endswith(".csv"):
            filename += ".csv"

        os.makedirs(
            EXPORT_FOLDER,
            exist_ok=True,
        )

        filepath = os.path.join(
            EXPORT_FOLDER,
            filename,
        )

        self.current_df.to_csv(
            filepath,
            index=False,
        )

        self.logger.info(
            "Exported current weather to %s",
            filepath,
        )

        print(
            f"\nCurrent weather exported to:\n{filepath}\n"
        )

        # ==========================================
    # Menu
    # ==========================================
    async def refresh_data(self):

    cities = await self.geocode_all()

    weather = await self.fetch_all_weather(cities)

    self.save_current_csv(weather)

    self.save_forecast_csv(weather)

    self.load_dataframes()

    async def menu(self) -> None:

        while True:

            print(MENU)

            choice = input(
                "Select an option: "
            ).strip()

            match choice:

                case "1":

                    self.summary_table()

                case "2":

                    self.temperature_comparison()

                case "3":

                    self.humidity_analysis()

                case "4":

                    city = input(
                        "Enter city name: "
                    ).strip()

                    self.forecast(city)

                case "5":

                    try:

                        temperature = float(
                            input(
                                "Enter minimum temperature: "
                            )
                        )

                        self.filter_temperature(
                            temperature
                        )

                    except ValueError:

                        print(
                            "\nInvalid temperature.\n"
                        )

                case "6":

                    await self.refresh_data()

                case "7":

                    print("\n1. Export Current Weather")
                    print("2. Export Forecast")

                    export_choice = input(
                        "\nSelect: "
                    ).strip()

                    filename = input(
                        "Enter filename: "
                    ).strip()

                    if export_choice == "1":

                        self.export_csv(
                            filename
                        )

                    elif export_choice == "2":

                        self.export_csv(
                            filename
                        )

                    else:

                        print(
                            "\nInvalid option.\n"
                        )

                case "0":

                    self.logger.info(
                        "Application closed."
                    )

                    break

                case _:

                    print(
                        "\nInvalid option.\n"
                    )

                    async def run(self):

    if self.data_exists():

        self.load_dataframes()

    else:

        await self.refresh_data()

    await self.menu()

    await self.api.close()